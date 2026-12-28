require "bcrypt"
require "erb"
require "fast_blank"
require "json"
require "websocket_mask"

# Distinguish SDK calls from a built-in implementation of the same gem.
methods = {
  "bcrypt" => BCrypt::Engine.method(:__bc_crypt),
  "erb" => ERB::Util.method(:html_escape),
  "fast_blank" => "".method(:blank?),
  "websocket-driver" => WebSocket::Mask.method(:mask)
}
methods.each do |name, method|
  raise "Missing SDK binding for #{name}" unless method.source_location&.first&.include?("/gruby_entry_")
end
versions = methods.keys.to_h { |name| [name, GRUBY_NATIVE_GEMS.fetch(name)] }

# Exercise the two binary APIs once at startup, using fixed demo data.
hash = BCrypt::Password.create("demo", cost: 4)
raise "bcrypt failed" unless hash == "demo" && hash != "other"
mask = WebSocket::Mask.method(:mask)
data = "Ruby\0".b
masked = mask.call(data, "abcd")
raise "mask failed" unless masked != data && mask.call(masked, "abcd") == data

run lambda { |env|
  request = Rack::Request.new(env)
  case request.path_info
  when "/"
    name = request.GET["name"]
    if name.is_a?(String) && (name.bytesize > 1024 || !name.valid_encoding?)
      next [400, {"content-type" => "text/plain"}, ["Use a valid name up to 1024 bytes"]]
    end
    name = "Ruby" if !name.is_a?(String) || name.blank_as?
    html = <<~HTML
      <!doctype html>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Native gems on Rack</title>
      <main>
        <h1>Hello, #{ERB::Util.html_escape(name)}!</h1>
        <form action="/" method="get">
          <label>Your name <input name="name" placeholder="Ruby"></label>
          <button>Greet</button>
        </form>
        <p>#{RUBY_PLATFORM} / #{GRUBY_NATIVE_MODE}</p>
        <a href="/status">Gem versions</a>
      </main>
    HTML
    [200, {"content-type" => "text/html; charset=utf-8"}, [html]]
  when "/status"
    body = JSON.generate(platform: RUBY_PLATFORM, mode: GRUBY_NATIVE_MODE, gems: versions)
    [200, {"content-type" => "application/json"}, [body]]
  else
    [404, {"content-type" => "text/plain"}, ["Not found"]]
  end
}
