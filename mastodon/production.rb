require "/mastodon/config/environments/production"
Rails.application.configure do
  config.eager_load = false
  config.cache_store = :memory_store
  config.force_ssl = false
  config.active_job.queue_adapter = :inline
end
