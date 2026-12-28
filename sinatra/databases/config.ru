require "sinatra/base"
require "json"
if ENV["GRUBY_LOCAL"] == "1"
  require "sqlite3"
else
  require "pg"
  require "mysql2"
end
require "nokogiri"
require "nio"
require "bcrypt"
require "openssl"

if defined?(GRUBY_PUREGO)
  raise "unexpected native gems" unless GRUBY_NATIVE_GEMS.empty?
else
  raise "expected native bcrypt" unless GRUBY_NATIVE_GEMS.fetch("bcrypt") == "3.1.22" && $LOADED_FEATURES.include?("bcrypt_ext.so")
end

class Records < Sinatra::Base
  set :environment, :test
  set :raise_errors, true
  set :show_exceptions, false
  if ENV["GRUBY_LOCAL"] == "1"
    LOCAL_DB = SQLite3::Database.new(":memory:")
    LOCAL_DB.execute("CREATE TABLE notes (id INTEGER PRIMARY KEY, body TEXT)")
    begin
      LOCAL_DB.transaction do
        LOCAL_DB.execute("INSERT INTO notes VALUES (?, ?)", [43, "must roll back"])
        raise "cancel"
      end
    rescue RuntimeError => e
      raise unless e.message == "cancel"
    end
    raise "rollback failed" unless LOCAL_DB.get_first_value("SELECT COUNT(*) FROM notes").zero?
  else
    PG_DB = PG.connect
    MYSQL_DB = Mysql2::Client.new
    PG_DB.exec("CREATE TEMPORARY TABLE notes (id INT PRIMARY KEY, body TEXT)")
    MYSQL_DB.query("CREATE TEMPORARY TABLE notes (id INT PRIMARY KEY, body TEXT)")

    begin
      PG_DB.transaction do |conn|
        conn.exec_params("INSERT INTO notes VALUES ($1, $2)", [43, "must roll back"])
        raise "cancel"
      end
    rescue RuntimeError => e
      raise unless e.message == "cancel"
    end
    raise "rollback failed" unless PG_DB.exec("SELECT * FROM notes").ntuples.zero?
  end

  post "/notes" do
    body = Nokogiri::HTML(params.fetch("html")).at_css("main p.note").text
    id = Integer(Nokogiri::XML(params.fetch("xml")).at_xpath("//note")["id"])
    IO.pipe do |reader, writer|
      selector = NIO::Selector.new
      monitor = selector.register(reader, :r)
      raise unless selector.select(0).nil?
      writer.write(body)
      raise unless selector.select(0) == [monitor] && monitor.readable?
      body = reader.read(body.bytesize).force_encoding(Encoding::UTF_8)
      selector.close
    end
    password = BCrypt::Password.create(params.fetch("secret"), cost: 4)
    raise unless password == params.fetch("secret") && !(password == "wrong")
    key = OpenSSL::Random.random_bytes(32)
    digest = OpenSSL::HMAC.hexdigest("SHA256", key, body)
    raise unless OpenSSL.secure_compare(digest, OpenSSL::HMAC.hexdigest("SHA256", key, body))
    if defined?(LOCAL_DB)
      LOCAL_DB.transaction { LOCAL_DB.execute("INSERT INTO notes VALUES (?, ?)", [id, body]) }
    else
      PG_DB.transaction do |conn|
        conn.exec_params("INSERT INTO notes VALUES ($1, $2)", [id, body])
      end
      stmt = MYSQL_DB.prepare("INSERT INTO notes VALUES (?, ?)")
      stmt.execute(id, body)
      stmt.close
    end
    status 201
    content_type :json
    JSON.generate(id: id, authenticated: true)
  end

  get "/notes/:id" do
    id = Integer(params.fetch("id"))
    content_type :json
    if defined?(LOCAL_DB)
      body = LOCAL_DB.get_first_value("SELECT body FROM notes WHERE id = ?", [id])
      halt 404 unless body
      JSON.generate(sqlite: body)
    else
      a = PG_DB.exec_params("SELECT body FROM notes WHERE id = $1", [id])
      b = MYSQL_DB.prepare("SELECT body FROM notes WHERE id = ?").execute(id)
      halt 404 if a.ntuples.zero? || b.count.zero?
      JSON.generate(postgres: a.getvalue(0, 0), mysql: b.first.fetch("body"))
    end
  end
end
run Records
