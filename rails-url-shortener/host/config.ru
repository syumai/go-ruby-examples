require "securerandom"
ENV["SECRET_KEY_BASE"] ||= SecureRandom.hex(64)
require_relative "boot"
run Rack::Builder.parse_file("/url/config.ru")
