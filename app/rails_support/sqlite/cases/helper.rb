# Single-database test boot for the upstream SQLite adapter files.
require "active_record"
require "active_support/test_case"
require "active_support/testing/autorun"
require "support/adapter_helper"

ActiveRecord::Base.establish_connection(adapter: "sqlite3", database: ":memory:", reaping_frequency: 0)
class ActiveRecord::SQLite3TestCase < ActiveSupport::TestCase
  include AdapterHelper

  def with_env_tz(zone)
    old, ENV["TZ"] = ENV["TZ"], zone
    yield
  ensure
    ENV["TZ"] = old
  end

  def with_timezone_config(default:)
    old = ActiveRecord.default_timezone
    ActiveRecord.default_timezone = default
    yield
  ensure
    ActiveRecord.default_timezone = old
  end
end
