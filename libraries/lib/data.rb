require 'json'
require 'csv'
require 'yaml'
require 'tomlrb'
require 'multi_json'
require 'bigdecimal'
require 'rexml/document'
require 'zlib'
require 'base64'
require 'digest/sha2'

orders = CSV.parse("item,price\ntea,3.50\ncake,2.25\n", headers: true)
total = orders.sum { |row| BigDecimal(row['price']) }
raise unless total == BigDecimal('5.75')
config = Tomlrb.parse("shop = 'Tokyo'")
payload = YAML.safe_load(YAML.dump(config)).merge('total' => total.to_s('F'))
encoded = Base64.strict_encode64(Zlib.deflate(JSON.generate(payload)))
decoded = Zlib.inflate(Base64.strict_decode64(encoded))
raise unless MultiJson.load(decoded) == payload
xml = REXML::Document.new("<order><total>#{payload['total']}</total></order>")
raise unless xml.root.elements['total'].text == '5.75'
puts Digest::SHA256.hexdigest(decoded)
