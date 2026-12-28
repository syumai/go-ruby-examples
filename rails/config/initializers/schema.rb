# Initialize a new store once, preserving existing rows across restarts.
ActiveSupport.on_load(:active_record) do
  ActiveRecord::Schema.verbose = false
  load Rails.root.join("db/schema.rb") unless ActiveRecord::Base.connection.table_exists?(:products)
  load Rails.root.join("db/beans.rb") unless ActiveRecord::Base.connection.table_exists?(:beans)
end
