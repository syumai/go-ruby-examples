# This sample starts with a fresh guest SQLite database for each application.
ActiveSupport.on_load(:active_record) do
  ActiveRecord::Schema.verbose = false
  load Rails.root.join("db/schema.rb") unless ActiveRecord::Base.connection.table_exists?(:products)
end
