ENV["DATABASE_URL"] = "sqlite3:/data/shortener.sqlite3?reaping_frequency=0" if ENV["GRUBY_DATA_DIR"]
require "securerandom"
ENV["SECRET_KEY_BASE"] ||= SecureRandom.hex(64)
require_relative "boot"
run Rack::Builder.parse_file("/url/config.ru")
