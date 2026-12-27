require_relative "boot"
run Rack::Builder.parse_file("/url/config.ru")
