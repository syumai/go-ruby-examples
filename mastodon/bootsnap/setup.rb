# The upstream setup requires a native extension even with the cache off.
raise LoadError, 'Bootsnap requires native code' unless ENV['DISABLE_BOOTSNAP'] == '1'
