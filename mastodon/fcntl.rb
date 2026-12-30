# Terrapin loads this unconditionally. WASI has no host pipe descriptors.
module Fcntl
  def self.const_missing(name)
    raise NotImplementedError, "fcntl #{name} unavailable on WASI"
  end
end
