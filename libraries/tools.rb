require 'optparse'
require 'colorize'
require 'terminal-table'
require 'diff/lcs'
require 'rspec/expectations'
require 'ruby-progressbar'
require 'stringio'
require 'logger'

include RSpec::Matchers
opts = {}
OptionParser.new { |p| p.on('--count N', Integer) { |n| opts[:n] = n } }.parse!(%w[--count 3])
expect(opts[:n]).to eq(3)
expect(Diff::LCS.lcs(%w[a b c], %w[a c])).to eq(%w[a c])
out = StringIO.new
progress = ProgressBar.create(total: opts[:n], output: out)
opts[:n].times { progress.increment }
expect(progress.finished?).to be(true)
Logger.new(out).info('complete')
expect(out.string).to match(/complete/)
puts Terminal::Table.new(rows: [['status', 'passed'.green]])
