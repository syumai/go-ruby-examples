# CRuby normally spawns a child Ruby for these snippets. Use a fresh
# receiver inside the dedicated Set VM and keep the original assertions.
require 'test/unit'
require 'stringio'

module EnvUtil
  def self.under_gc_stress
    old = GC.stress
    GC.stress = true
    yield
  ensure
    GC.stress = old
  end
end

module SetSupport
  def assert_separately(args, source)
    assert_empty args
    Object.new.extend(Test::Unit::Assertions).instance_eval(source)
  end

  def assert_in_out_err(args, source, out, err)
    stdout, stderr = $stdout, $stderr
    begin
      $stdout, $stderr = StringIO.new, StringIO.new
      assert_separately(args, source)
      assert_equal out, $stdout.string.lines
      assert_equal err, $stderr.string.lines
    ensure
      $stdout, $stderr = stdout, stderr
    end
  end

  def assert_no_memory_leak(*)
    omit 'Per-process RSS is unavailable in WASI'
  end

  def setup
    super
    omit 'ObjectSpace.memsize_of requires the objspace extension' if method_name == 'test_xor_compacts_result'
  end
end
