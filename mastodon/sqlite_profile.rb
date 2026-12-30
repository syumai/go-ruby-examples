# Keep PostgreSQL expressions in Mastodon's source. Translate only the known
# query shapes at the adapter boundary, before SQLite prepares a statement.
module SQLiteProfile
  private

  def raw_execute(sql, ...)
    if sql.include?('WITH RECURSIVE search_tree(')
      sql = sql.gsub('ARRAY[id]', "printf('/%020d/', id)")
               .gsub('path || statuses.id', "path || printf('%020d/', statuses.id)")
               .gsub('NOT statuses.id = ANY(path)', "instr(path, printf('/%020d/', statuses.id)) = 0")
               .gsub('array_length(path, 1)', '((length(path) - 1) / 21)')
    elsif sql.include?('"terms_of_service')
      sql = sql.gsub(/effective_date ([<>]) now\(\)/) { "effective_date #{$1} CURRENT_TIMESTAMP" }
    end
    super(sql, ...)
  end
end
ActiveRecord::Base.connection.class.prepend(SQLiteProfile)

# Render the existing Vite asset without an inline SVG transformer.
module ProfileLogo
  def logo_as_symbol_wordmark
    image_tag frontend_asset_path('images/logo-symbol-wordmark.svg'), class: 'logo logo--wordmark', alt: 'Mastodon'
  end
end
BrandingHelper.prepend(ProfileLogo)
