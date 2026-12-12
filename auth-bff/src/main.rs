mod auth;
mod controllers;
mod middleware;
mod models;
mod python_client;
mod services;
mod state;

use crate::controllers::chat_controller;
use crate::controllers::init_controller;
use crate::controllers::user_controller;
use crate::middleware::{ApiTokenMiddlewareFactory, JwtMiddlewareFactory};
use crate::state::AppState;
use actix_web::{web, App, HttpServer};

#[actix_web::main]
async fn main() -> std::io::Result<()> {
    std::env::set_var("RUST_LOG", "info,debug,actix_web=info");
    env_logger::init();

    let state = AppState::new().await;
    let state_data = web::Data::new(state);

    let port = std::env::var("PORT").unwrap_or_else(|_| "8080".to_string());
    let bind_addr = format!("0.0.0.0:{}", port);

    HttpServer::new(move || {
        App::new().app_data(state_data.clone()).service(
            web::scope("/api")
                .configure(init_controller::config)
                .service(
                    web::scope("")
                        .wrap(ApiTokenMiddlewareFactory)
                        .configure(user_controller::config)
                        .service(
                            web::scope("")
                                .wrap(JwtMiddlewareFactory)
                                .configure(chat_controller::config),
                        ),
                ),
        )
    })
    .bind(&bind_addr)?
    .run()
    .await
}