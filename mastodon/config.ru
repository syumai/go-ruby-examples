require '/boot'
interactive = ENV.key?('MASTODON_DEMO_PASSWORD')
require '/local' if interactive

run lambda { |env|
  method = env['REQUEST_METHOD']
  path = env['PATH_INFO']
  if interactive
    if method == 'POST' && path == '/inbox'
      return LocalInbox.receive(env)
    elsif method == 'GET' && path == '/__jobs'
      return [200, {'content-type' => 'application/json'}, [LocalJobs::DONE.to_json]]
    elsif method == 'POST' && %w[/auth/sign_in /api/v1/statuses].include?(path)
      env.delete('HTTP_X_HTTP_METHOD_OVERRIDE')
      return [400, {}, []] if Rack::Request.new(env).POST.key?('_method')
      return Rails.application.call(env)
    end
  end
  if %w[GET HEAD].include?(method)
    Rails.application.call(env)
  else
    [405, {'allow' => 'GET, HEAD', 'content-type' => 'text/plain'}, ['Unavailable in this demo']]
  end
}
Rails.application.load_server
