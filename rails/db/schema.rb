ActiveRecord::Schema[8.1].define(version: 1) do
  create_table :products do |t|
    t.string :name, null: false
    t.timestamps
  end
end
