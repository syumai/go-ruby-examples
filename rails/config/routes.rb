Rails.application.routes.draw do
  root "home#index"
  get "visits", to: "home#visits"
  resources :products, only: [:create, :show]
  get "hello/:name", to: "home#show"
end
