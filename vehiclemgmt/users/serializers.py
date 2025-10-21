# users/serializers.py
from rest_framework import serializers
from django.contrib.auth.models import User
from rest_framework.exceptions import ValidationError
from django.contrib.auth.password_validation import validate_password

class UserLoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        email = data.get("email")
        password = data.get("password")

        if not (email and password):
            raise serializers.ValidationError("Both email and password are required.")

        # Find user by email (case-insensitive)
        user = User.objects.filter(email__iexact=email).first()
        if not user:
            raise serializers.ValidationError("Invalid credentials.")

        # Check hashed password
        if not user.check_password(password):
            raise serializers.ValidationError("Invalid credentials.")

        if not user.is_active:
            raise serializers.ValidationError("User is inactive.")

        data["user"] = user
        return data

class UserUpdateSerializer(serializers.Serializer):
    email = serializers.EmailField(required=False)
    username = serializers.CharField(required=False)
    first_name = serializers.CharField(required=False, allow_blank=True)
    last_name = serializers.CharField(required=False, allow_blank=True)
    phone_number = serializers.CharField(required=False, allow_blank=True)
    
    def validate_username(self, value):
        """Check if username already exists for another user"""
        user = self.context.get('user')
        if User.objects.filter(username__iexact=value).exclude(id=user.id).exists():
            raise ValidationError("This username is already taken.")
        return value
    
    def validate_phone_number(self, value):
        """Validate phone number format (optional)"""
        if value:
            # Remove spaces and check if it's numeric
            cleaned = value.replace(' ', '').replace('-', '')
            if not cleaned.isdigit():
                raise ValidationError("Phone number must contain only digits.")
            if len(cleaned) < 10 or len(cleaned) > 15:
                raise ValidationError("Phone number must be between 10 and 15 digits.")
        return value
    
    def validate(self, attrs):
        """Overall validation"""
        if not attrs:
            raise ValidationError("At least one field must be provided for update.")
        return attrs
    
    def update(self, instance, validated_data):
        """Update user instance"""
        # Update User model fields
        instance.username = validated_data.get('username', instance.username)
        instance.first_name = validated_data.get('first_name', instance.first_name)
        instance.last_name = validated_data.get('last_name', instance.last_name)
        instance.save()
        
        # Update profile phone number if it exists
        phone_number = validated_data.get('phone_number')
        if phone_number is not None and hasattr(instance, 'profile'):
            instance.profile.contact_number = phone_number
            instance.profile.save()
        
        return instance

class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(required=True, write_only=True)
    new_password = serializers.CharField(required=True, write_only=True)
    confirm_password = serializers.CharField(required=True, write_only=True)
    
    def validate_old_password(self, value):
        """Verify old password is correct"""
        user = self.context.get('user')
        if not user.check_password(value):
            raise ValidationError("Old password is incorrect.")
        return value
    
    def validate_new_password(self, value):
        """Validate new password using Django's password validators"""
        user = self.context.get('user')
        try:
            validate_password(value, user=user)
        except ValidationError as e:
            raise ValidationError(list(e.messages))
        return value
    
    def validate(self, attrs):
        """Check if new passwords match and differ from old password"""
        old_password = attrs.get('old_password')
        new_password = attrs.get('new_password')
        confirm_password = attrs.get('confirm_password')
        
        # Check if new password matches confirm password
        if new_password != confirm_password:
            raise ValidationError({"confirm_password": "New passwords do not match."})
        
        # Check if new password is different from old password
        if old_password == new_password:
            raise ValidationError({"new_password": "New password must be different from old password."})
        
        return attrs
    
    def save(self):
        """Update user password"""
        user = self.context.get('user')
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user
    