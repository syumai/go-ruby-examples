require_relative "boot"
require "rails/all"
Bundler.require(*Rails.groups)

module Store
  class Application < Rails::Application
    config.load_defaults 8.1
    config.eager_load = false
    config.secret_key_base = ENV.fetch("SECRET_KEY_BASE")
    config.logger = ActiveSupport::Logger.new($stderr)
    config.active_storage.variant_processor = :disabled
  end
end
