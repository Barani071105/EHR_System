"""
AI Prediction Views
Handles medical image predictions for:
- Brain Tumor Detection
- ECG Analysis
- Diabetes Risk Assessment
"""

from django.shortcuts import render
from django.views import View
from django.http import JsonResponse
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt, ensure_csrf_cookie
from django.core.files.storage import default_storage
from django.conf import settings
import os
import uuid
from datetime import datetime
import json
import mimetypes
import numpy as np
from PIL import Image
import io

# Global variables to store loaded models
_brain_tumor_model = None
_ecg_model = None

def load_brain_tumor_model():
    """Load brain tumor model once globally"""
    global _brain_tumor_model
    
    if _brain_tumor_model is not None:
        return _brain_tumor_model
    
    try:
        from tensorflow import keras
        model_path = os.path.join(settings.BASE_DIR, 'prediction', 'ml_models', 'brain_tumor_detector.h5')
        
        if os.path.exists(model_path):
            _brain_tumor_model = keras.models.load_model(model_path)
            print(f"Brain tumor model loaded successfully from {model_path}")
        else:
            print(f"Brain tumor model not found at {model_path}")
            _brain_tumor_model = None
    except ImportError:
        print("TensorFlow not installed. Brain tumor prediction will use dummy model.")
        _brain_tumor_model = None
    except Exception as e:
        print(f"Error loading brain tumor model: {e}")
        _brain_tumor_model = None
    
    return _brain_tumor_model


def load_ecg_model():
    """Load ECG model once globally"""
    global _ecg_model
    
    if _ecg_model is not None:
        return _ecg_model
    
    try:
        from tensorflow import keras
        # Try to load from .keras format first
        model_path = os.path.join(settings.BASE_DIR, 'prediction', 'ml_models', 'ecg_model.keras')
        
        if not os.path.exists(model_path):
            # Try .h5 format as fallback
            model_path = os.path.join(settings.BASE_DIR, 'prediction', 'ml_models', 'ecg_model.h5')
        
        if os.path.exists(model_path):
            _ecg_model = keras.models.load_model(model_path)
            print(f"ECG model loaded successfully from {model_path}")
        else:
            print(f"ECG model not found at {model_path}")
            _ecg_model = None
    except ImportError:
        print("TensorFlow not installed. ECG prediction will use dummy model.")
        _ecg_model = None
    except Exception as e:
        print(f"Error loading ECG model: {e}")
        _ecg_model = None
    
    return _ecg_model

def preprocess_image(image_file, target_size=(224, 224)):
    """
    Preprocess image for brain tumor detection model
    
    Args:
        image_file: Django uploaded file object
        target_size: tuple (height, width) for resizing
    
    Returns:
        numpy array ready for model prediction
    """
    try:
        # Read image from file object
        image_data = image_file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary (handle RGBA, grayscale, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to target size
        image = image.resize(target_size, Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        image_array = np.array(image)
        
        # Normalize pixel values (divide by 255)
        image_array = image_array.astype('float32') / 255.0
        
        # Expand dimensions for batch (add batch dimension)
        image_array = np.expand_dims(image_array, axis=0)
        
        return image_array
    
    except Exception as e:
        raise ValueError(f"Image preprocessing failed: {str(e)}")


def preprocess_ecg_image(image_file, target_size=(224, 224)):
    """
    Preprocess ECG image for model prediction
    
    Args:
        image_file: Django uploaded file object
        target_size: tuple (height, width) for resizing
    
    Returns:
        numpy array ready for model prediction
    """
    try:
        # Read image from file object
        image_data = image_file.read()
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary (handle RGBA, grayscale, etc.)
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Resize to target size
        image = image.resize(target_size, Image.Resampling.LANCZOS)
        
        # Convert to numpy array
        image_array = np.array(image)
        
        # Normalize pixel values (divide by 255)
        image_array = image_array.astype('float32') / 255.0
        
        # Expand dimensions for batch (add batch dimension)
        image_array = np.expand_dims(image_array, axis=0)
        
        return image_array
    
    except Exception as e:
        raise ValueError(f"ECG image preprocessing failed: {str(e)}")


class PredictionMixin:
    """Mixin for common prediction functionality"""
    
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'dcm'}
    max_file_size = 52428800  # 50MB
    
    def allowed_file(self, filename):
        """Check if file extension is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def validate_file(self, file):
        """Validate uploaded file"""
        if not file:
            return False, "No file provided"
        
        if file.name == '':
            return False, "No file selected"
        
        if not self.allowed_file(file.name):
            return False, f"Invalid file type. Allowed: {', '.join(self.allowed_extensions)}"
        
        if file.size > self.max_file_size:
            return False, f"File too large. Max size: 50MB"
        
        return True, "OK"
    
    def save_uploaded_file(self, file, prefix=''):
        """Save uploaded file to media folder"""
        # Generate unique filename
        ext = file.name.rsplit('.', 1)[1].lower()
        filename = f"{prefix}_{uuid.uuid4()}_{datetime.now().timestamp()}.{ext}"
        
        # Create reports folder in media directory if it doesn't exist
        upload_dir = os.path.join(settings.MEDIA_ROOT, 'reports', datetime.now().strftime('%Y/%m/%d'))
        os.makedirs(upload_dir, exist_ok=True)
        
        # Save file
        filepath = os.path.join(upload_dir, filename)
        with open(filepath, 'wb+') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        
        return filename, filepath
    
    # ==================== DUMMY PREDICTION FUNCTIONS ====================
    # These simulate AI predictions. Replace with actual ML models in production
    
    @staticmethod
    def predict_brain_tumor(image_file):
        """
        Brain Tumor Detection using trained Keras model
        
        Args:
            image_file: Path to image file or file object
        
        Returns:
            Dictionary with prediction results
        """
        try:
            # Load the model
            model = load_brain_tumor_model()
            
            if model is None:
                # Use dummy prediction if model not available
                return PredictionMixin._predict_brain_tumor_dummy()
            
            # If image_file is a path, open it
            if isinstance(image_file, str):
                with open(image_file, 'rb') as f:
                    image_file = f
                    image_array = preprocess_image(image_file)
            else:
                # Reset file pointer if it's a file object
                if hasattr(image_file, 'seek'):
                    image_file.seek(0)
                image_array = preprocess_image(image_file)
            
            # Make prediction
            prediction = model.predict(image_array, verbose=0)
            
            # Get confidence score (assuming binary classification)
            confidence_score = float(prediction[0][0]) if prediction.shape[-1] == 1 else float(np.max(prediction[0]))
            confidence_percent = confidence_score * 100
            
            # Determine result based on threshold (0.5)
            if confidence_score > 0.5:
                result_text = "Tumor Detected"
                severity = "High"
                recommendation = "⚠️ Brain tumor detected. Please consult a Neurologist immediately for further evaluation and treatment."
                risk_areas = ["Requires immediate medical attention", "MRI/CT scan recommended", "Specialist consultation essential"]
            else:
                result_text = "No Tumor Detected"
                severity = "Low"
                recommendation = "✓ No tumor detected in the analysis. Continue regular health check-ups."
                risk_areas = ["Continue routine monitoring", "Maintain healthy lifestyle", "Annual check-ups recommended"]
            
            return {
                'condition': 'Brain Tumor Detection',
                'prediction': result_text,
                'confidence': round(confidence_percent, 2),
                'severity': severity,
                'recommendation': recommendation,
                'risk_areas': risk_areas,
                'notes': 'AI-based analysis. Always verify results with medical professionals.',
                'raw_score': round(float(confidence_score), 4)
            }
        
        except Exception as e:
            # If prediction fails, use dummy
            print(f"Error during brain tumor prediction: {e}")
            return PredictionMixin._predict_brain_tumor_dummy()
    
    @staticmethod
    def _predict_brain_tumor_dummy():
        """Dummy brain tumor prediction (when model not available)"""
        return {
            'condition': 'Brain Tumor Detection',
            'prediction': 'Positive',
            'confidence': 92,
            'severity': 'High',
            'recommendation': 'Please consult a Neurologist immediately for further evaluation',
            'risk_areas': ['Temporal Lobe', 'Frontal Lobe'],
            'notes': 'This is a simulated prediction. ML model not loaded. Please verify with medical professionals.'
        }
    
    @staticmethod
    def predict_ecg(image_file):
        """
        ECG Analysis using trained Keras model
        
        Args:
            image_file: Path to image file or file object
        
        Returns:
            Dictionary with prediction results
        """
        try:
            # Load the model
            model = load_ecg_model()
            
            if model is None:
                # Use dummy prediction if model not available
                return PredictionMixin._predict_ecg_dummy()
            
            # If image_file is a path, open it
            if isinstance(image_file, str):
                with open(image_file, 'rb') as f:
                    image_array = preprocess_ecg_image(f)
            else:
                # Reset file pointer if it's a file object
                if hasattr(image_file, 'seek'):
                    image_file.seek(0)
                image_array = preprocess_ecg_image(image_file)
            
            # Make prediction
            prediction = model.predict(image_array, verbose=0)
            
            # Get confidence score (assuming binary classification)
            confidence_score = float(prediction[0][0]) if prediction.shape[-1] == 1 else float(np.max(prediction[0]))
            confidence_percent = confidence_score * 100
            
            # Determine result based on threshold (0.5)
            if confidence_score > 0.5:
                result_text = "Abnormal ECG Detected"
                severity = "High"
                recommendation = "⚠️ Abnormal ECG detected. Please consult a Cardiologist immediately for further evaluation."
                risk_areas = ["Requires immediate cardiac attention", "ECG monitoring recommended", "Specialist consultation essential"]
            else:
                result_text = "Normal ECG"
                severity = "Low"
                recommendation = "✓ Normal ECG detected. Continue regular health check-ups."
                risk_areas = ["Continue routine cardiac monitoring", "Maintain healthy lifestyle", "Annual check-ups recommended"]
            
            return {
                'condition': 'ECG Analysis',
                'prediction': result_text,
                'confidence': round(confidence_percent, 2),
                'severity': severity,
                'recommendation': recommendation,
                'risk_areas': risk_areas,
                'notes': 'AI-based analysis. Always verify results with medical professionals.',
                'raw_score': round(float(confidence_score), 4)
            }
        
        except Exception as e:
            # If prediction fails, use dummy
            print(f"Error during ECG prediction: {e}")
            return PredictionMixin._predict_ecg_dummy()
    
    @staticmethod
    def _predict_ecg_dummy():
        """Dummy ECG prediction (when model not available)"""
        return {
            'condition': 'ECG Analysis',
            'prediction': 'Abnormal',
            'confidence': 87,
            'severity': 'High',
            'recommendation': 'Please consult a Cardiologist immediately for further evaluation',
            'risk_areas': ['Irregular Rhythm', 'Tachycardia'],
            'notes': 'This is a simulated prediction. ML model not loaded. Please verify with medical professionals.'
        }
    
    @staticmethod
    def predict_diabetes(image_path):
        """Simulate Diabetes Risk Assessment"""
        # TODO: Replace with actual ML model for diabetes prediction
        return {
            'condition': 'Diabetes Risk Assessment',
            'prediction': 'High Risk',
            'confidence': 78,
            'blood_sugar_level': 'Elevated',
            'risk_score': 7.8,
            'recommendation': 'Get blood work done for confirmation and consult an endocrinologist',
            'lifestyle_changes': ['Reduce sugar intake', 'Increase exercise', 'Monitor diet regularly'],
            'notes': 'This is a simulated prediction. Please verify with medical professionals.'
        }


@method_decorator(csrf_exempt, name='dispatch')
class BrainTumorView(PredictionMixin, View):
    """Brain Tumor Detection via image upload"""
    
    def get(self, request):
        """Display brain tumor prediction page"""
        context = {
            'title': 'Brain Tumor Detection',
            'icon': '🧠',
            'description': 'Upload an MRI image for AI-powered brain tumor detection'
        }
        return render(request, 'prediction/brain.html', context)
    
    def dispatch(self, request, *args, **kwargs):
        """Override dispatch to exempt CSRF for all requests"""
        return super().dispatch(request, *args, **kwargs)
    
    def post(self, request):
        """Handle image upload and return prediction"""
        if 'file' not in request.FILES:
            return JsonResponse({'error': 'No file provided'}, status=400)
        
        file = request.FILES['file']
        
        # Validate file
        is_valid, message = self.validate_file(file)
        if not is_valid:
            return JsonResponse({'error': message}, status=400)
        
        try:
            # Save file first
            filename, filepath = self.save_uploaded_file(file, prefix='brain')
            
            # Get prediction using the saved file
            result = self.predict_brain_tumor(filepath)
            result['uploaded_file'] = filename
            result['uploaded_at'] = datetime.now().isoformat()
            
            return JsonResponse(result, status=200)
        except Exception as e:
            print(f"Error in BrainTumorView: {e}")
            return JsonResponse({'error': f'Processing failed: {str(e)}'}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class ECGView(PredictionMixin, View):
    """ECG Analysis via image upload"""
    
    def get(self, request):
        """Display ECG analysis page"""
        context = {
            'title': 'ECG Analysis',
            'icon': '❤️',
            'description': 'Upload an ECG image for AI-powered cardiac analysis'
        }
        return render(request, 'prediction/ecg.html', context)
    
    def post(self, request):
        """Handle image upload and return prediction"""
        if 'file' not in request.FILES:
            return JsonResponse({'error': 'No file provided'}, status=400)
        
        file = request.FILES['file']
        
        # Validate file
        is_valid, message = self.validate_file(file)
        if not is_valid:
            return JsonResponse({'error': message}, status=400)
        
        try:
            # Save file
            filename, filepath = self.save_uploaded_file(file, prefix='ecg')
            
            # Get prediction using actual ML model
            result = self.predict_ecg(filepath)
            result['uploaded_file'] = filename
            result['uploaded_at'] = datetime.now().isoformat()
            
            return JsonResponse(result, status=200)
        except Exception as e:
            return JsonResponse({'error': f'Processing failed: {str(e)}'}, status=500)


@method_decorator(csrf_exempt, name='dispatch')
class DiabetesView(View):
    """Diabetes Prediction based on medical parameters"""
    
    def get(self, request):
        """Display diabetes prediction form"""
        context = {
            'title': 'Diabetes Prediction',
            'icon': '🩺',
            'description': 'Enter your medical parameters for diabetes risk prediction'
        }
        return render(request, 'prediction/diabetes.html', context)
    
    def post(self, request):
        """Handle form submission and return prediction"""
        try:
            # Get form data
            pregnancies = request.POST.get('pregnancies', '')
            glucose = request.POST.get('glucose', '')
            blood_pressure = request.POST.get('blood_pressure', '')
            skin_thickness = request.POST.get('skin_thickness', '')
            insulin = request.POST.get('insulin', '')
            bmi = request.POST.get('bmi', '')
            diabetes_pedigree = request.POST.get('diabetes_pedigree', '')
            age = request.POST.get('age', '')
            
            # Validate inputs
            errors = []
            
            if not pregnancies:
                errors.append('Pregnancies is required')
            elif not self._is_valid_number(pregnancies):
                errors.append('Pregnancies must be a valid number')
            elif float(pregnancies) < 0:
                errors.append('Pregnancies cannot be negative')
            
            if not glucose:
                errors.append('Glucose Level is required')
            elif not self._is_valid_number(glucose):
                errors.append('Glucose Level must be a valid number')
            elif not (0 < float(glucose) <= 200):
                errors.append('Glucose Level should be between 1 and 200')
            
            if not blood_pressure:
                errors.append('Blood Pressure is required')
            elif not self._is_valid_number(blood_pressure):
                errors.append('Blood Pressure must be a valid number')
            elif not (0 < float(blood_pressure) <= 200):
                errors.append('Blood Pressure should be between 1 and 200')
            
            if not skin_thickness:
                errors.append('Skin Thickness is required')
            elif not self._is_valid_number(skin_thickness):
                errors.append('Skin Thickness must be a valid number')
            elif float(skin_thickness) < 0:
                errors.append('Skin Thickness cannot be negative')
            
            if not insulin:
                errors.append('Insulin Level is required')
            elif not self._is_valid_number(insulin):
                errors.append('Insulin Level must be a valid number')
            elif float(insulin) < 0:
                errors.append('Insulin Level cannot be negative')
            
            if not bmi:
                errors.append('BMI is required')
            elif not self._is_valid_number(bmi):
                errors.append('BMI must be a valid number')
            elif not (10 < float(bmi) <= 60):
                errors.append('BMI should be between 10 and 60')
            
            if not diabetes_pedigree:
                errors.append('Diabetes Pedigree Function is required')
            elif not self._is_valid_number(diabetes_pedigree):
                errors.append('Diabetes Pedigree Function must be a valid number')
            elif float(diabetes_pedigree) < 0:
                errors.append('Diabetes Pedigree Function cannot be negative')
            
            if not age:
                errors.append('Age is required')
            elif not self._is_valid_number(age):
                errors.append('Age must be a valid number')
            elif not (1 <= float(age) <= 120):
                errors.append('Age should be between 1 and 120')
            
            # If there are validation errors, return them
            if errors:
                return JsonResponse({
                    'success': False,
                    'errors': errors
                }, status=400)
            
            # Convert to floats
            input_data = [
                float(pregnancies),
                float(glucose),
                float(blood_pressure),
                float(skin_thickness),
                float(insulin),
                float(bmi),
                float(diabetes_pedigree),
                float(age)
            ]
            
            # Load model and make prediction
            result = self._predict_diabetes(input_data)
            
            return JsonResponse(result, status=200)
        
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': f'Prediction failed: {str(e)}'
            }, status=500)
    
    @staticmethod
    def _is_valid_number(value):
        """Check if value is a valid number"""
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False
    
    @staticmethod
    def _predict_diabetes(input_data):
        """Make diabetes prediction using trained model"""
        try:
            import numpy as np
            import pickle
            from sklearn.preprocessing import StandardScaler
            
            # Try to load the actual trained model
            model_path = os.path.join(settings.BASE_DIR, 'diabetes_model.pkl')
            scaler_path = os.path.join(settings.BASE_DIR, 'diabetes_scaler.pkl')
            
            # Use dummy model if actual model doesn't exist
            if not os.path.exists(model_path):
                return DiabetesView._predict_diabetes_dummy(input_data)
            
            # Load the trained model and scaler
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
            
            if os.path.exists(scaler_path):
                with open(scaler_path, 'rb') as f:
                    scaler = pickle.load(f)
            else:
                scaler = StandardScaler()
            
            # Prepare input data
            input_array = np.array(input_data).reshape(1, -1)
            
            # Scale the data
            scaled_input = scaler.transform(input_array)
            
            # Make prediction
            prediction = model.predict(scaled_input)[0]
            
            # Get probability if available
            if hasattr(model, 'predict_proba'):
                probabilities = model.predict_proba(scaled_input)[0]
                confidence = max(probabilities) * 100
            else:
                confidence = 85  # Default confidence
            
            # Generate recommendation based on prediction
            is_diabetic = int(prediction) == 1
            
            if is_diabetic:
                recommendation = "⚠️ You have elevated diabetes risk. Please consult with an endocrinologist for further testing and confirmation."
                health_tips = [
                    "✓ Schedule regular blood tests",
                    "✓ Monitor your blood glucose levels",
                    "✓ Follow a low-sugar diet",
                    "✓ Increase physical activity to at least 150 minutes per week",
                    "✓ Maintain a healthy weight"
                ]
            else:
                recommendation = "✓ Your diabetes risk appears to be low. Continue maintaining a healthy lifestyle."
                health_tips = [
                    "✓ Keep exercising regularly",
                    "✓ Maintain a balanced diet",
                    "✓ Monitor your weight",
                    "✓ Get regular health check-ups",
                    "✓ Reduce stress through meditation or yoga"
                ]
            
            return {
                'success': True,
                'prediction': 'Diabetic' if is_diabetic else 'Not Diabetic',
                'confidence': round(confidence, 2),
                'risk_level': 'High Risk' if is_diabetic else 'Low Risk',
                'recommendation': recommendation,
                'health_tips': health_tips,
                'timestamp': datetime.now().isoformat()
            }
        
        except ImportError:
            # If sklearn not available, use dummy prediction
            return DiabetesView._predict_diabetes_dummy(input_data)
    
    @staticmethod
    def _predict_diabetes_dummy(input_data):
        """Dummy diabetes prediction (when model not available)"""
        # Simple heuristic: if glucose > 126 or age > 50, likely diabetic
        glucose = input_data[1]
        age = input_data[7]
        bmi = input_data[5]
        
        # Calculate simple risk score
        risk_score = 0
        if glucose > 126:
            risk_score += 30
        if bmi > 30:
            risk_score += 25
        if age > 45:
            risk_score += 20
        if input_data[6] > 0.5:  # diabetes_pedigree
            risk_score += 25
        
        is_diabetic = risk_score > 50
        confidence = min(95, 50 + risk_score / 2)
        
        if is_diabetic:
            recommendation = "⚠️ Based on your medical parameters, you have elevated diabetes risk. Please consult with an endocrinologist for further testing."
            health_tips = [
                "✓ Schedule regular blood tests",
                "✓ Monitor your blood glucose levels",
                "✓ Follow a low-sugar diet",
                "✓ Increase physical activity to at least 150 minutes per week",
                "✓ Maintain a healthy weight"
            ]
        else:
            recommendation = "✓ Based on your medical parameters, your diabetes risk appears to be low. Continue maintaining a healthy lifestyle."
            health_tips = [
                "✓ Keep exercising regularly",
                "✓ Maintain a balanced diet",
                "✓ Monitor your weight",
                "✓ Get regular health check-ups",
                "✓ Reduce stress through meditation or yoga"
            ]
        
        return {
            'success': True,
            'prediction': 'Diabetic' if is_diabetic else 'Not Diabetic',
            'confidence': round(confidence, 2),
            'risk_level': 'High Risk' if is_diabetic else 'Low Risk',
            'recommendation': recommendation,
            'health_tips': health_tips,
            'timestamp': datetime.now().isoformat()
        }


class PredictionStatusView(View):
    """Health check endpoint for prediction service"""
    
    def get(self, request):
        """Return service status"""
        return JsonResponse({
            'status': 'ready',
            'version': '1.0.0',
            'supported_models': ['brain_tumor', 'ecg', 'diabetes'],
            'timestamp': datetime.now().isoformat()
        }, status=200)
