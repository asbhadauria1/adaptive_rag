use crate::{
    auth::{generate_jwt, hash_password, verify_password},
    models::{CreateUserRequest, LoginRequest, TokenResponse},
    state::{AppState, UserDoc},
};
use actix_web::{web, HttpResponse};
use log::{error, info};
use mongodb::bson::doc;
use serde_json::json;

async fn create_user(
    state: web::Data<AppState>,
    payload: web::Json<CreateUserRequest>,
) -> HttpResponse {
    let username = payload.username.trim();
    if username.is_empty() || payload.password.is_empty() {
        return HttpResponse::BadRequest().json(json!({"error": "Username and password required"}));
    }

    if let Ok(Some(_)) = state
        .users_col
        .find_one(doc! { "username": username })
        .await
    {
        return HttpResponse::Conflict().json(json!({"error": "Username already exists"}));
    }

    let hashed = hash_password(&payload.password);
    let user_doc = UserDoc {
        username: username.to_string(),
        password_hash: hashed,
    };

    match state.users_col.insert_one(user_doc).await {
        Ok(_) => {
            info!("Persisted user '{}' in MongoDB Atlas", username);
            HttpResponse::Ok().json(json!({"status": "created"}))
        }
        Err(e) => {
            error!("Failed to insert user '{}': {:?}", username, e);
            HttpResponse::InternalServerError().json(json!({"error": "Database error"}))
        }
    }
}

async fn login(state: web::Data<AppState>, payload: web::Json<LoginRequest>) -> HttpResponse {
    let username = payload.username.trim();
    match state
        .users_col
        .find_one(doc! { "username": username })
        .await
    {
        Ok(Some(user)) if verify_password(&payload.password, &user.password_hash) => {
            let jwt = generate_jwt(username, &state.jwt_secret);
            HttpResponse::Ok().json(TokenResponse {
                api_token: None,
                jwt: Some(jwt),
            })
        }
        _ => HttpResponse::Unauthorized().finish(),
    }
}

pub fn config(cfg: &mut web::ServiceConfig) {
    cfg.service(web::resource("/create_user").route(web::post().to(create_user)))
        .service(web::resource("/login").route(web::post().to(login)));
}