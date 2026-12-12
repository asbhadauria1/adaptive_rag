use mongodb::{bson::doc, options::IndexOptions, Client, Collection, IndexModel};
use serde::{Deserialize, Serialize};
use std::{
    collections::HashSet,
    sync::{Arc, Mutex},
};

#[derive(Debug, Serialize, Deserialize, Clone)]
pub struct UserDoc {
    pub username: String,
    pub password_hash: String,
}

#[derive(Clone)]
pub struct AppState {
    pub api_tokens: Arc<Mutex<HashSet<String>>>,
    pub users_col: Collection<UserDoc>,
    pub jwt_secret: Arc<String>,
}

impl AppState {
    pub async fn new() -> Self {
        let mongo_uri = std::env::var("MONGODB_URL")
            .expect("MONGODB_URL environment variable must be set");
        let db_name = std::env::var("MONGODB_DB_NAME")
            .unwrap_or_else(|_| "adaptive_rag".to_string());
        let jwt_secret = std::env::var("JWT_SECRET")
            .unwrap_or_else(|_| "super_secret_jwt_key".to_string());

        let client = Client::with_uri_str(&mongo_uri)
            .await
            .expect("Failed to connect to MongoDB Atlas");
        let db = client.database(&db_name);
        let users_col = db.collection::<UserDoc>("users");

        let index = IndexModel::builder()
            .keys(doc! { "username": 1 })
            .options(IndexOptions::builder().unique(true).build())
            .build();
        let _ = users_col.create_index(index).await;

        AppState {
            api_tokens: Arc::new(Mutex::new(HashSet::new())),
            users_col,
            jwt_secret: Arc::new(jwt_secret),
        }
    }
}