$LOAD_PATH.unshift(*Dir['/extras/*/lib'])
require 'mock_redis'
module LocalRedis
  class Store < MockRedis
    def respond_to?(name, *args) = name != :eval && super
    def publish(channel, data) = 0 # No streaming subscribers.
  end
  DB = Store.new
  def connection = DB
end
RedisConnection.prepend(LocalRedis)
# Client middleware and the application must share the same in-memory pool.
module LocalSidekiqPool
  def redis_pool = RedisConnection.pool
end
Sidekiq.default_configuration.singleton_class.prepend(LocalSidekiqPool)

module SQLiteNetwork
  def contained_by(value)
    subnet = IPAddr.new(value)
    where(ip: distinct.pluck(:ip).compact.select { |ip| subnet.include?(ip) })
  end
end
UserIp.singleton_class.prepend(SQLiteNetwork)

module SQLiteCounters
  private

  def duplicate_values(...)
    super.map do |sql|
      sql.sub('GREATEST(account_stats.last_status_at, ', "max(coalesce(account_stats.last_status_at, ''), ").sub('::timestamp)', ')')
    end
  end
end
Account.prepend(SQLiteCounters)

require 'redis_lock'
require 'wasi/jobs'

class Sanitize
  def self.fragment(text, config)
    Rails::HTML::SafeListSanitizer.new.sanitize(text)
  end
end

module SQLiteWebhooks
  private

  def webhooks_for_event
    Webhook.enabled.select { |hook| hook.events.include?(@event.type) }.map(&:id)
  end
end
WebhookService.prepend(SQLiteWebhooks)

module LocalJobs
  DONE = Hash.new(0)
  def raw_push(payloads)
    payloads.each do |job|
      name = job.fetch('class').to_s
      args = Sidekiq.load_json(Sidekiq.dump_json(job.fetch('args')))
      WASI::Jobs.enqueue(at: job['at'] || Time.now.to_f) do
        Rails.application.executor.wrap do
          name.constantize.new.perform(*args)
          DONE[name] += 1
          if name == 'ActivityPub::DistributionWorker' && ENV['MASTODON_PEER']
            status = Status.find(args.first)
            if status.local? && status.public_visibility?
              data = Object.new.extend(Payloadable).serialize_payload(status, ActivityPub::CreateNoteSerializer)
              WASI::Jobs::Delivery.new(data.to_json)
            end
          end
        end
      end
    end
    true
  end
end
Sidekiq::Client.prepend(LocalJobs)

module LocalInbox
  def self.receive(env)
    secret = ENV['GRUBY_INBOX_TOKEN']
    unless @remote && secret && secret.bytesize >= 32 &&
           ActiveSupport::SecurityUtils.secure_compare(env['HTTP_AUTHORIZATION'].to_s, "Bearer #{secret}")
      return [401, {}, []]
    end
    bad = [422, {}, []]
    return bad unless env['CONTENT_TYPE'] == 'application/activity+json'
    body = env['rack.input'].read(65537)
    return bad unless body && body.bytesize <= 65536
    doc = JSON.parse(body)
    return bad unless Hash === doc && doc['type'] == 'Create' && doc['actor'] == @remote.uri
    note = doc['object']
    return bad unless Hash === note && note['type'] == 'Note' && note['attributedTo'] == @remote.uri
    uri = note['id']
    return bad unless uri.to_s.match?(%r{\A#{Regexp.escape(@remote.uri)}/statuses/[0-9]+\z}) && doc['id'] == "#{uri}/activity"
    return bad unless note['to'] == ['https://www.w3.org/ns/activitystreams#Public'] &&
                      note['attachment'] == [] && note['tag'] == [] && !note['inReplyTo'] && String === note['content']
    # This profile does not fetch reply collections or handle relays.
    return bad if doc.key?('signature') || doc.key?('proof')
    note.delete('replies')
    Rails.application.executor.wrap do
      unless Status.exists?(uri: uri)
        ActivityPub::ProcessingWorker.perform_async(@remote.id, doc.to_json, 1, 'Account')
      end
    end
    [202, {}, []]
  rescue JSON::ParserError
    bad
  end

  def self.setup(peer)
    raise 'expected localhost peer' unless /\Alocalhost:\d+\z/.match?(peer) && peer != ENV['LOCAL_DOMAIN']
    Account.insert!({ username: 'gruby', domain: peer, uri: "http://#{peer}/ap/users/1",
                      url: "http://#{peer}/@gruby", last_webfingered_at: Time.now })
    @remote = Account.find_by!(domain: peer)
  end
end

password = ENV.delete('MASTODON_DEMO_PASSWORD')
raise 'provide a temporary password of at least 16 bytes' unless (16..72).cover?(password.bytesize)
User.find(1).update_columns(encrypted_password: Devise::Encryptor.digest(User, password), approved: true, current_sign_in_at: nil)
LocalInbox.setup(ENV['MASTODON_PEER']) if ENV['MASTODON_PEER']
