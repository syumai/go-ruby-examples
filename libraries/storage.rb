require "sqlite3"
require "msgpack"

order = { "items" => ["紅茶", "Coffee"], "quantity" => 2 }
db = SQLite3::Database.new("/tmp/orders.sqlite3")
begin
  db.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, payload BLOB NOT NULL)")
  db.transaction do
    db.execute("INSERT INTO orders (payload) VALUES (?)", [SQLite3::Blob.new(order.to_msgpack)])
  end
  bytes = db.get_first_value("SELECT payload FROM orders WHERE id = ?", [db.last_insert_row_id])
  raise "binary round trip failed" unless MessagePack.unpack(bytes) == order
  puts "SQLite #{SQLite3::SQLITE_VERSION}, MessagePack #{MessagePack::VERSION}"
ensure
  db.close
end
