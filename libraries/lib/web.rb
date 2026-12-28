require 'addressable/uri'
require 'public_suffix'
require 'ipaddr'
require 'jwt'
require 'securerandom'
require 'mustermann'
require 'rack'
require 'rack/test'

uri = Addressable::URI.parse('https://shop.example.com/books/42')
raise unless PublicSuffix.domain(uri.host) == 'example.com'
raise unless IPAddr.new('192.0.2.0/24').include?('192.0.2.10')
id = Mustermann.new('/books/:id').params(uri.path).fetch('id')
key = SecureRandom.random_bytes(32)
token = JWT.encode({'id'=>id},key,'HS256')
raise unless JWT.decode(token,key,true,algorithm:'HS256').first['id'] == '42'
client = Rack::Test::Session.new(->(env) { [200, {}, [env['PATH_INFO']]] })
client.get uri.path
raise unless client.last_response.body == '/books/42'
puts uri.host
