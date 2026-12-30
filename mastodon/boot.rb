ENV['RAILS_ENV'] = ENV['RACK_ENV'] = 'production'
require 'securerandom'
ENV["LOCAL_DOMAIN"] ||= "localhost:9292"
ENV["ALTERNATE_DOMAINS"] = "127.0.0.1"
%w[PRIMARY_KEY DETERMINISTIC_KEY KEY_DERIVATION_SALT].each do |key|
  ENV["ACTIVE_RECORD_ENCRYPTION_#{key}"] = SecureRandom.hex(32)
end
Dir.chdir('/mastodon')
ENV['SECRET_KEY_BASE'] ||= SecureRandom.hex(64)
require 'json'
require 'openssl'
# The upstream list of network exceptions references this class at boot.
module OpenSSL::SSL
  class SSLError < OpenSSL::OpenSSLError; end unless defined?(SSLError)
end
require 'nokogiri'
require 'pg'
require 'bcrypt'
ENV['GEM_PATH'] = '/rails_gems:/usr/local/lib/ruby/gems/4.1.0'
require 'rubygems'
Gem.clear_paths
ENV['BUNDLE_GEMFILE'] = '/Gemfile.gruby'
ENV["MT_CPU"] = "0"
require 'bundler/setup'

$LOAD_PATH.unshift('/', '/mastodon/lib')
# Keep the Ruby libraries and adapters supplied with gruby ahead of native-only gems.
paths = Dir['/vendor/*/lib', '/vendor/concurrent-ruby-*/lib/concurrent-ruby']
$LOAD_PATH.concat(paths.reject do |path|
  %r{^/vendor/(prism|bundler|json|pg|nokogiri|bcrypt|openssl|bigdecimal|date|stringio|psych|racc|strscan|io-console|zlib|erb|cgi|etc|digest)-[0-9]}.match?(path)
end)
require 'rails'
require 'active_record/railtie'
require 'action_controller/railtie'
require 'action_view/railtie'
require 'action_mailer/railtie'
require 'active_job/railtie'
require 'mail'
require 'haml/util'
require '/haml_attributes'
require 'haml/attribute_builder'
require 'haml/rails_helpers'
ActiveSupport.on_load(:action_view) { include Haml::RailsHelpers }
ActionView::Template.register_template_handler(:gruby_haml, ->(_template, source) { source })

%w[
  link_header uts58 simple_form opentelemetry-api addressable/uri
  http/errors parslet stoplight/error seahorse/client/networking_error omniauth
  discard pundit kaminari browser http_accept_language sanitize/config propshaft
  active_model_serializers rack/attack redis sidekiq lograge kt-paperclip devise doorkeeper
  simple-navigation chewy json/canonicalization devise/strategies/authenticatable devise-two-factor pghero
].each do |feature|
  require feature
end
ENV['RAILS_SERVE_STATIC_FILES'] = 'true'
ENV['DISABLE_BOOTSNAP'] = '1'
$LOAD_PATH.unshift('/')
require 'terrapin'
require '/mastodon/config/application'
Mastodon::Application.configure do
  config.paths.add "config/database", with: "/database.yml"
  config.paths.add "config/environments", with: "/production.rb"
  config.paths.add "config/initializers", with: "/mastodon/config/profile", glob: "**/*.rb"
end
require '/mastodon/config/environment'
Chewy.request_strategy = :bypass
require '/activity'
require '/sqlite_profile'
