# Stage only these browser modules in the Rack static file root.
assets = $(guest)/rails/app/javascript/assets
define copy_hotwire
	cp $(guest)/vendor/turbo-rails-*/app/assets/javascripts/turbo.min.js $(assets)/turbo.js
	cp $(guest)/vendor/stimulus-rails-*/app/assets/javascripts/stimulus.min.js $(assets)/stimulus.js
endef
