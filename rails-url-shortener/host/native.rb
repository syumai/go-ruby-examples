# Exercise the extension entry points independently of Rails and Bundler.
require "rubygems"
$LOAD_PATH.unshift(*Dir["/locked/gems/*/lib"].sort)
require "json"
require "sqlite3"
require "bigdecimal"
require "date"
require "msgpack"
require "erb"
require "erb/escape"
require "prism"
require "ruby/prism"
require "websocket_mask"
require "racc/parser"
require "bootsnap"
require "bootsnap/compile_cache"
require "bootsnap/bootsnap"
require "puma/puma_http11"
require "debug/frame_info"
require "rbs"

raise "wrong SQLite engine" unless SQLite3::SQLITE_VERSION == "3.53.2"
db = SQLite3::Database.new(":memory:")
raise unless db.get_first_value("SELECT sqlite_version()") == SQLite3::SQLITE_VERSION
db.close
raise unless JSON.parse(JSON.generate([42])) == [42]
raise unless Prism.parse("x = 42").success?
raise unless Prism::VERSION == GRUBY_NATIVE_GEMS.fetch("prism")
raise unless Ruby::Prism.parse_file("/url/Gemfile").success?
raise unless MessagePack.unpack([42].to_msgpack) == [42]
raise unless Date.new(2024, 2, 29).leap?
raise unless BigDecimal("1.25") * 4 == 5
raise unless Racc::Parser::Racc_Runtime_Type == "c"

%w[sqlite3/sqlite3_native json/ext/parser json/ext/generator bigdecimal date_core
   msgpack/msgpack erb/escape prism/prism websocket_mask racc/cparse bootsnap/bootsnap
   puma/puma_http11 debug/debug rbs_extension].each do |feature|
  raise "missing native feature #{feature}" unless $LOADED_FEATURES.include?("#{feature}.so")
end
puts "Loaded 14 static features from #{GRUBY_NATIVE_GEMS.size} locked gems"
