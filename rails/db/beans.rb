# Install sample inventory once, including on databases created by the API example.
ActiveRecord::Schema.define do
  create_table :beans do |t|
    t.string :name, null: false
    t.string :roast, null: false
    t.integer :grams, null: false
    t.text :notes
    t.timestamps
  end
  execute <<~SQL
    INSERT INTO beans (name, roast, grams, notes, created_at, updated_at) VALUES
      ('エチオピア イルガチェフェ', 'light', 180, 'ベルガモットと白桃のような香り。朝の一杯に。', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
      ('グアテマラ アンティグア', 'medium', 120, 'キャラメルの甘さと、ナッツの香ばしい余韻。', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP),
      ('インドネシア マンデリン', 'dark', 75, 'ビターチョコレートのようなコク。ミルクと好相性。', CURRENT_TIMESTAMP, CURRENT_TIMESTAMP)
  SQL
end
