require 'sequel'
require 'hashie'
require 'active_support/core_ext/hash/keys'
require 'active_support/core_ext/string/inflections'
require 'dry/inflector'
require 'i18n'
require 'concurrent/map'
require 'semantic'
require 'zeitwerk'

db = Sequel.mock
query = db[:products].where(active: true).order(:name).sql
raise unless query.include?('ORDER BY name')
record = Hashie::Mash.new({'name' => 'Ruby'}.symbolize_keys)
raise unless 'sales_order'.camelize == 'SalesOrder'
raise unless Dry::Inflector.new.pluralize('child') == 'children'
I18n.backend.store_translations(:en, hello: 'Hi %{name}')
cache = Concurrent::Map.new
cache[:hello] = I18n.t(:hello, name: record.name)
raise unless cache[:hello] == 'Hi Ruby'
raise unless Semantic::Version.new('2.0.0') > Semantic::Version.new('1.9.9')
Dir.mkdir('/models')
File.write('/models/order.rb', 'class Order; end')
loader = Zeitwerk::Loader.new
loader.push_dir('/models')
loader.setup
raise unless Order.name == 'Order'
puts query
