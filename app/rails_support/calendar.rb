require 'date'
require 'tzinfo'
module LocalTimezone
  def local(*args)
    id = ENV["TZ"]
    return super if id.nil? || id.empty? || id == 'UTC'
    zone = TZInfo::Timezone.get(id)
    civil = utc(*args)
    new(civil.year,civil.month,civil.day,civil.hour,civil.min,civil.sec+civil.subsec, in: zone)
  rescue TZInfo::InvalidTimezoneIdentifier
    super
  end
end
Time.singleton_class.prepend(LocalTimezone)
module DateShift
  def >>(months)
    super(months.is_a?(Float) ? months.floor : months)
  end
end
Date.prepend(DateShift)
