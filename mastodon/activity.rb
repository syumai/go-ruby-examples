# In a single-worker demo, keep counters in memory and count distinct IDs
# exactly instead of using Redis HyperLogLog. Only ActivityTracker uses this.
class LocalActivity
  def initialize
    @cache = ActiveSupport::Cache::MemoryStore.new
  end

  def incrby(key, value) = @cache.increment(key, value)
  def get(key) = @cache.read(key)
  def mget(*keys) = keys.map { |key| get(key) }
  def pfadd(key, value) = @cache.write(key, (get(key) || Set.new).add(value))
  def pfcount(*keys) = keys.reduce(Set.new) { |ids, key| ids.merge(get(key) || []) }.size
  def expire(key, ttl) = @cache.write(key, get(key), expires_in: ttl)
end

module LocalActivityStorage
  STORE = LocalActivity.new
  def redis = STORE
end

ActivityTracker.prepend(LocalActivityStorage)

# This profile has no background workers. Read any local refresh metadata
# through the same Rails cache as the rest of the read-only application.
module LocalRefresh
  private

  def fetch_data_from_redis
    data = Rails.cache.read(@redis_key) || {}
    @status, @result_count = data.values_at('status', 'result_count')
  end
end
AsyncRefresh.prepend(LocalRefresh)
