require 'erb'
require 'erubi'
require 'liquid'
require 'mustache'
require 'tilt'
require 'builder'
require 'kramdown'
require 'rouge'

name = 'Ruby'
template = 'Hello <%= name %>'
raise unless ERB.new(template).result(binding) == 'Hello Ruby'
raise unless eval(Erubi::Engine.new(template).src, binding) == 'Hello Ruby'
raise unless Tilt::ERBTemplate.new { template }.render(nil, name: name) == 'Hello Ruby'
raise unless Liquid::Template.parse('Hello {{ name }}').render('name' => name) == 'Hello Ruby'
raise unless Mustache.render('Hello {{name}}', name: name) == 'Hello Ruby'
raise unless Builder::XmlMarkup.new.item(name) == '<item>Ruby</item>'
raise unless Kramdown::Document.new('**Ruby**').to_html.include?('<strong>Ruby</strong>')
puts Rouge.highlight('puts 42', 'ruby', 'html')
