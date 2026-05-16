import pandas as pd
import numpy as np
from sklearn.preprocessing import MinMaxScaler, LabelEncoder
import joblib
import tensorflow as tf
from tensorflow.keras import layers, models, Input

def attention_block(inputs):
    # Simple self-attention mechanism for research-grade models
    # This learns which time-steps in the 24-hour window are most important
    u = layers.Dense(64, activation='tanh')(inputs)
    a = layers.Dense(1, activation='softmax')(u)
    output = layers.Multiply()([inputs, a])
    return output

def build_attention_model(input_shape):
    inputs = Input(shape=input_shape)
    
    # Core LSTM layer
    x = layers.LSTM(64, return_sequences=True)(inputs)
    x = layers.Dropout(0.2)(x)
    
    # Attention Layer (The Unique Research Part)
    x = attention_block(x)
    
    # Final processing
    x = layers.Flatten()(x)
    x = layers.Dense(32, activation='relu')(x)
    outputs = layers.Dense(1)(x)
    
    model = models.Model(inputs=inputs, outputs=outputs)
    model.compile(optimizer='adam', loss='mse')
    return model

def train_model():
    print("--- Phase 1: Loading & Cleaning Data ---")
    df = pd.read_csv('metro_interstate_traffic_volume.csv')
    df['date_time'] = pd.to_datetime(df['date_time'])
    df = df.sort_values('date_time')

    # Encoding weather
    le = LabelEncoder()
    df['weather_encoded'] = le.fit_transform(df['weather_main'])
    df['hour'] = df['date_time'].dt.hour
    df['day_of_week'] = df['date_time'].dt.dayofweek

    features = ['traffic_volume', 'temp', 'hour', 'day_of_week', 'weather_encoded']
    data = df[features].values

    print("--- Phase 2: Scaling & Sequencing ---")
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data)
    joblib.dump(scaler, 'traffic_scaler.save')

    def create_sequences(data, seq_length):
        X, y = [], []
        for i in range(len(data) - seq_length):
            X.append(data[i:(i + seq_length)])
            y.append(data[i + seq_length, 0])
        return np.array(X), np.array(y)

    SEQUENCE_LENGTH = 24
    X, y = create_sequences(scaled_data, SEQUENCE_LENGTH)

    train_size = int(len(X) * 0.8)
    X_train, X_test = X[:train_size], X[train_size:]
    y_train, y_test = y[:train_size], y[train_size:]

    print("--- Phase 3: Building Attention-LSTM Model ---")
    model = build_attention_model((24, 5))
    model.summary()
    
    print("Starting training (5 epochs)...")
    model.fit(X_train, y_train, epochs=5, batch_size=64, validation_split=0.1, verbose=1)

    print("--- Phase 4: Saving Model ---")
    model.save('traffic_flow_model.h5')
    print("Success! 'traffic_flow_model.h5' and 'traffic_scaler.save' are ready.")

    # Quick evaluation
    test_loss = model.evaluate(X_test, y_test, verbose=0)
    print(f"Model Training Complete. Test Loss (MSE): {test_loss}")

if __name__ == "__main__":
    train_model()
