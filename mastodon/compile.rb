# Compile upstream templates at build time. Haml 7 needs native Prism.
Dir.chdir('.local/guest')
$LOAD_PATH.unshift(*Dir['vendor/{haml,temple,tilt,thor,activesupport}-[0-9]*/lib'].map { |d| File.absolute_path(d) })
require "active_support/core_ext/string/output_safety"
require 'haml'
File.write("haml_attributes.rb", "Haml::BOOLEAN_ATTRIBUTES = Set.new(#{Haml::BOOLEAN_ATTRIBUTES.to_a.inspect})\n")
Dir.glob('mastodon/app/views/**/*.haml').each do |file|
  engine = Haml::Engine.new(generator: Temple::Generators::RailsOutputBuffer,
                            use_html_safe: true, streaming: true, buffer_class: 'ActionView::OutputBuffer',
                            disable_capture: true, filename: "/#{file}",
                            format: file.end_with?('.xml.haml') ? :xhtml : :html)
  compiled = engine.call(File.read(file))
  File.write(file.delete_suffix('.haml') + '.gruby_haml', compiled)
  File.delete(file)
end
