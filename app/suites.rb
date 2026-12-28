require_relative 'setup'
require '/tests/forwardable/test/lib/helper' if %w[jruby strscan forwardable].include?(ARGV.first)
ENV['MT_CPU']='0'
ENV['MT_NO_PLUGINS']='1'
name=ARGV.shift
paths=case name
when 'sqlite3'
  require 'rubygems'
  require_relative 'rails_support/cooperative'
  $LOAD_PATH.unshift('/tests/sqlite3-ruby/test')
  require 'helper'
  Minitest::Assertions.diff = nil
  %w[backup collation database_flags database_readonly database_readwrite
     encoding integration integration_aggregate integration_open_close
     integration_resultset integration_statement pragmas resource_cleanup result_set statement statement_execute].map do |file|
    "/tests/sqlite3-ruby/test/test_#{file}.rb"
  end
when 'sinatra'
  require 'rubygems'
  %w[indifferent_hash filter request response erb helpers settings].map{|s| "/tests/sinatra/test/#{s}_test.rb"}
when 'forwardable'
  ['/tests/forwardable/test/test_cruby.rb']
when 'rack'
  %w[auth_basic body_proxy cascade conditional_get config content_length content_type etag head headers media_type method_override mime mock_request null_logger recursive sendfile static urlmap].map{|s| "/tests/rack/test/spec_#{s}.rb"}
when 'roda'
  ENV['GEM_HOME']='/gems'
  require 'rubygems'
  %w[cache composition define_roda_method env freeze matchers optimization opts plugin redirect request response route version].map{|s| "/tests/roda/spec/#{s}_spec.rb"}
when 'csv'
  Dir['/tests/csv/test/csv/{parse,write}/test_*.rb'] + %w[test_data_converters test_row test_table test_tsv test_patterns].map{|s|"/tests/csv/test/csv/#{s}.rb"}
when 'uri'
  %w[file ftp http ldap mailto ws wss].map{|s|"/tests/uri/test/uri/test_#{s}.rb"}
when 'strscan'
  ['/tests/strscan/test/strscan/test_stringscanner.rb']
when 'set'
  ['/tests/set/test/test_set.rb']
when 'jruby'
  Dir['/tests/jruby/*.rb']
else
  Dir["/tests/#{name}/test/**/test_*.rb"]
end
raise 'No files' if paths.empty?
puts "Loaded suite #{name}: #{paths.length} files"
paths.sort.each{|f|require f}
if name == 'set'
  require_relative 'set_support'
  TC_Set.prepend(SetSupport)
end
