ENV["RAILS_DATABASE"] = "/data/production.sqlite3" if ENV["GRUBY_DATA_DIR"]
require "securerandom"
ENV["SECRET_KEY_BASE"] ||= SecureRandom.hex(64)
require_relative "config/environment"
use Rack::Static, urls: ["/assets"], root: Rails.root.join("app/javascript").to_s
run Rails.application
Rails.application.load_server
