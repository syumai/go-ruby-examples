require 'psych'
module TrustedOrderedMaps
  def load(yaml, **options)
    options[:permitted_classes] ||= [Symbol, Psych::Omap]
    super(yaml, **options)
  end
end
Psych.singleton_class.prepend(TrustedOrderedMaps)
