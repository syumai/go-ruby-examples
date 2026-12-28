require "securerandom"
ENV["SECRET_KEY_BASE"] ||= SecureRandom.hex(64)
require_relative "config/environment"
run Rails.application
Rails.application.load_server
