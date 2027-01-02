$LOAD_PATH.unshift("/logger", "/stdlib", "/stdlib/#{RUBY_PLATFORM}")
require "rbconfig"
$LOAD_PATH << "/compat"
gems = GRUBY_NATIVE_GEMS
gems.each_key { |name| $LOAD_PATH.unshift("/native/#{name}/lib") }
require "json"
require "date"
require "bigdecimal"
require "stringio"
require "strscan"
raise unless JSON.parse(JSON.generate([42])) == [42]
raise unless Date.new(2024, 2, 29).leap?
raise unless BigDecimal("0.25") * 4 == 1
raise unless StringIO.new("ruby").read == "ruby"
raise unless StringScanner.new("hello").scan(/\w+/) == "hello"
if gems.key?("sqlite3")
  require "sqlite3"
  db = SQLite3::Database.new(":memory:")
  raise unless db.get_first_value("select 6*7") == 42
  db.close
end
if gems.key?("msgpack")
  require "msgpack"
  raise unless MessagePack.unpack([42].to_msgpack) == [42]
end
if gems.key?("prism")
  require "prism"
  require "ruby/prism"
  raise unless Prism.parse("x = 42").success? && Ruby::Prism.parse("a = 1").success?
end
gems.each do |name, version|
  mod = {"json"=>JSON, "date"=>Date, "bigdecimal"=>BigDecimal,
         "strscan"=>StringScanner, "stringio"=>StringIO}[name]
  mod = SQLite3 if name == "sqlite3"
  mod = MessagePack if name == "msgpack"
  mod = Prism if name == "prism"
  next unless mod && mod.const_defined?(:VERSION, false)
  raise "#{name} #{mod::VERSION} vs #{version}" unless mod::VERSION == version
end
if gems.key?("erb")
  require "erb"
  require "erb/escape"
  raise unless ERB::Util.html_escape("a&b") == "a&amp;b"
end
require "websocket_mask" if gems.key?("websocket-driver")
require "racc/parser" if gems.key?("racc")
if gems.key?("bootsnap")
  require "bootsnap"
  require "bootsnap/compile_cache"
  require "bootsnap/bootsnap"
end
require "debug/frame_info" if gems.key?("debug")
require "puma/puma_http11" if gems.key?("puma")
require "rbs" if gems.key?("rbs")
if gems.key?("bcrypt")
  require "bcrypt"
  hash = BCrypt::Password.create("ruby", cost: 4)
  raise unless hash == "ruby" && !(hash == "other")
end
expected.each do |name, version, feature|
  raise "wrong build for #{name}" unless gems.fetch(name) == version
  raise "missing #{feature}" unless $LOADED_FEATURES.include?("#{feature}.so")
end
raise "unexpected native gem" unless gems.size == expected.map(&:first).uniq.size
gems
