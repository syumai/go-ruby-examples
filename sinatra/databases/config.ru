require "sinatra/base"
require "json"
require "pg"
require "mysql2"
require "nokogiri"
require "nio"
require "bcrypt"
require "openssl"

if ENV["GRUBY_NATIVE_BCRYPT"] == "1"
  raise "expected native bcrypt" unless GRUBY_NATIVE_GEMS.fetch("bcrypt") == "3.1.22" && $LOADED_FEATURES.include?("bcrypt_ext.so")
end

class Records < Sinatra::Base
  set :environment, :test
  set :raise_errors, true
  set :show_exceptions, false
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

  post "/notes" do
    body = Nokogiri::HTML(params.fetch("html")).at_css("main p.note").text
    id = Integer(Nokogiri::XML(params.fetch("xml")).at_xpath("//note")["id"])
    IO.pipe do |reader, writer|
      selector = NIO::Selector.new
      monitor = selector.register(reader, :r)
      raise unless selector.select(0).nil?
      writer.write(body)
      raise unless selector.select(0) == [monitor] && monitor.readable?
      body = reader.read(body.bytesize)
      selector.close
    end
    password = BCrypt::Password.create(params.fetch("secret"), cost: 4)
    raise unless password == params.fetch("secret") && !(password == "wrong")
    key = OpenSSL::Random.random_bytes(32)
    digest = OpenSSL::HMAC.hexdigest("SHA256", key, body)
    raise unless OpenSSL.secure_compare(digest, OpenSSL::HMAC.hexdigest("SHA256", key, body))
    PG_DB.transaction do |conn|
      conn.exec_params("INSERT INTO notes VALUES ($1, $2)", [id, body])
    end
    stmt = MYSQL_DB.prepare("INSERT INTO notes VALUES (?, ?)")
    stmt.execute(id, body)
    stmt.close
    status 201
    content_type :json
    JSON.generate(id: id, authenticated: true)
  end

  get "/notes/:id" do
    id = Integer(params.fetch("id"))
    a = PG_DB.exec_params("SELECT body FROM notes WHERE id = $1", [id])
    b = MYSQL_DB.prepare("SELECT body FROM notes WHERE id = ?").execute(id)
    halt 404 if a.ntuples.zero? || b.count.zero?
    content_type :json
    JSON.generate(postgres: a.getvalue(0, 0), mysql: b.first.fetch("body"))
  end
end
run Records
