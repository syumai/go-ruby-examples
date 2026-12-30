require '/boot'

# This local, ephemeral preview does not accept credentials or mutations.
run lambda { |env|
  if %w[GET HEAD].include?(env['REQUEST_METHOD'])
    Rails.application.call(env)
  else
    [405, {'allow' => 'GET, HEAD', 'content-type' => 'text/plain'}, ['Read-only demo']]
  end
}
Rails.application.load_server
