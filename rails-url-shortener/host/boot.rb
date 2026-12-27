require "/setup"
$LOAD_PATH.unshift("/host", "/rails_support")
ENV["BUNDLE_GEMFILE"] = "/host/Gemfile"
ENV["GEM_PATH"] = "/rails_gems:/usr/local/lib/ruby/gems/4.1.0"
ENV["MT_CPU"] = "0"
ENV["MT_NO_PLUGINS"] = "1"
ENV["PARALLEL_WORKERS"] = "1"
ENV["DATABASE_URL"] ||= "sqlite3:/url/storage/#{ENV.fetch("RAILS_ENV")}.sqlite3?reaping_frequency=0"

require "rubygems"
require "error_highlight"
Dir.chdir("/url")
require "/url/config/application"
# Keep unused Action Cable websocket dependencies out of this HTTP-only guest.
Rails.application.config.before_initialize { Rails.application.config.eager_load = false } if Rails.env.production?
require "/url/config/environment"
ActiveRecord::Schema.verbose = false
ActiveRecord::Base.connection_pool.migration_context.migrate
