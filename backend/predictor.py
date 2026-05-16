import tensorflow as tf
import joblib
import numpy as np
import pandas as pd

class TrafficPredictor:
    def __init__(self, model_path='traffic_flow_model.h5', scaler_path='traffic_scaler.save'):
        # Load the trained model and scaler
        self.model = tf.keras.models.load_model(model_path)
        self.scaler = joblib.load(scaler_path)
        print("Model and Scaler loaded successfully.")

    def predict(self, input_sequence):
        """
        input_sequence: A numpy array of shape (24, 5) 
        (last 24 hours with 5 features each)
        """
        # Ensure the sequence is shaped correctly for LSTM (1, 24, 5)
        input_data = np.array(input_sequence).reshape(1, 24, 5)
        
        # Scale the input data
        # Note: In a real scenario, we'd scale based on the scaler's params.
        # Since we're passing already scaled data for the demo, or raw data...
        # Let's assume raw data is passed to this function.
        scaled_input = self.scaler.transform(input_data.reshape(-1, 5)).reshape(1, 24, 5)
        
        # Make prediction
        prediction_scaled = self.model.predict(scaled_input, verbose=0)
        
        # Inverse transform to get back to real traffic volume numbers
        # We need to create a dummy array for the scaler to inverse transform correctly
        dummy = np.zeros((1, 5))
        dummy[0, 0] = prediction_scaled[0, 0] # Traffic volume is at index 0
        inverse = self.scaler.inverse_transform(dummy)
        
        return float(inverse[0, 0])

# Singleton instance
predictor = TrafficPredictor()
