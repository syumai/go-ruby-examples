require 'json'
run lambda { |env|
  req = Rack::Request.new(env)
  payload = {framework: 'rack', message: "Hello, #{req.params.fetch('name', 'Ruby')}!"}
  [200, {'content-type' => 'application/json'}, [JSON.generate(payload)]]
}
