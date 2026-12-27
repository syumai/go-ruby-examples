require 'roda'
class App < Roda
  plugin :json
  route do |r|
    r.root { {framework: 'roda', message: "Hello, #{r.params.fetch('name', 'Ruby')}!"} }
    r.post('echo') { {text: r.body.read} }
  end
end
