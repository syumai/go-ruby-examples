Rails.application.routes.draw do
  root "home#index"
  get "visits", to: "home#visits"
  resources :products, except: [:new, :edit]
  get "hello/:name", to: "home#show"
end
