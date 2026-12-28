Rails.application.routes.draw do
  get "/", to: "home#index", constraints: ->(req) { req.query_parameters.key?("name") || req.format.json? }
  root "beans#index"
  resources :beans
  get "visits", to: "home#visits"
  resources :products, except: [:new, :edit]
  get "hello/:name", to: "home#show"
end
