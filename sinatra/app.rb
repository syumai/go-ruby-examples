require 'sinatra/base'
require 'json'
class App < Sinatra::Base
  get '/' do
    content_type :json
    JSON.generate(framework: 'sinatra', message: "Hello, #{params.fetch('name', 'Ruby')}!")
  end
end
