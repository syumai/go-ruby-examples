class Bean < ActiveRecord::Base
  ROASTS = { "light" => "浅煎り", "medium" => "中煎り", "dark" => "深煎り" }.freeze

  normalizes :name, with: ->(name) { name.strip }
  validates :name, presence: { message: "豆の名前を入力してください。" },
                   length: { maximum: 60, message: "豆の名前は60文字以内で入力してください。" }
  validates :roast, inclusion: { in: ROASTS.keys, message: "焙煎度を選択してください。" }
  validates :grams, numericality: { only_integer: true, in: 0..9999, message: "残量は0〜9999の整数で入力してください。" }
  validates :notes, length: { maximum: 500, message: "メモは500文字以内で入力してください。" }

  def roast_name
    ROASTS.fetch(roast)
  end
end
