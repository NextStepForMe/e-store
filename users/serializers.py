from rest_framework import serializers
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from .models import UserProfile, UserAddress, UserPaymentMethod, UserActivity


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    password_confirm = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password', 'password_confirm']

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords don't match.")
        return data

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(**validated_data)
        return user


class UserProfileSerializer(serializers.ModelSerializer):
    user = serializers.StringRelatedField(read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True)
    first_name = serializers.CharField(source='user.first_name', read_only=True)
    last_name = serializers.CharField(source='user.last_name', read_only=True)
    username = serializers.CharField(source='user.username', read_only=True)
    date_of_birth = serializers.DateField(required=False, allow_null=True)

    class Meta:
        model = UserProfile
        fields = [
            'user', 'username', 'email', 'first_name', 'last_name',
            'phone', 'date_of_birth', 'gender', 'bio', 'avatar',
            'email_verified', 'phone_verified', 'is_seller',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['email_verified', 'phone_verified', 'created_at', 'updated_at']


class UserUpdateSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=False)
    first_name = serializers.CharField(required=False)
    last_name = serializers.CharField(required=False)

    class Meta:
        model = UserProfile
        fields = [
            'email', 'first_name', 'last_name', 'phone', 'date_of_birth',
            'gender', 'bio', 'avatar'
        ]

    def validate_email(self, value):
        user = self.context['request'].user
        if User.objects.filter(email=value).exclude(pk=user.pk).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def update(self, instance, validated_data):
        # Update User fields
        user_fields = ['email', 'first_name', 'last_name']
        for field in user_fields:
            if field in validated_data:
                setattr(instance.user, field, validated_data.pop(field))
        instance.user.save()

        # Update Profile fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        return instance


class PasswordChangeSerializer(serializers.Serializer):
    current_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True, validators=[validate_password])
    new_password_confirm = serializers.CharField(required=True)

    def validate_current_password(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Current password is incorrect.")
        return value

    def validate(self, data):
        if data['new_password'] != data['new_password_confirm']:
            raise serializers.ValidationError("New passwords don't match.")
        return data

    def save(self):
        user = self.context['request'].user
        user.set_password(self.validated_data['new_password'])
        user.save()
        return user


class UserAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserAddress
        fields = [
            'id', 'address_type', 'is_default', 'address_line_1', 'address_line_2',
            'city', 'state', 'postal_code', 'country', 'landmark', 'notes',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user
        return super().create(validated_data)


class UserPaymentMethodSerializer(serializers.ModelSerializer):
    card_number = serializers.CharField(write_only=True, required=False)
    expiry_date = serializers.CharField(write_only=True, required=False)
    cvv = serializers.CharField(write_only=True, required=False)

    class Meta:
        model = UserPaymentMethod
        fields = [
            'id', 'payment_type', 'is_default', 'card_number', 'expiry_date',
            'cvv', 'card_number_last4', 'card_brand', 'expiry_month',
            'expiry_year', 'bank_name', 'account_number_last4',
            'gateway_token', 'gateway_customer_id', 'is_active',
            'created_at', 'updated_at'
        ]
        read_only_fields = [
            'card_number_last4', 'card_brand', 'expiry_month', 'expiry_year',
            'account_number_last4', 'gateway_token', 'gateway_customer_id',
            'created_at', 'updated_at'
        ]

    def validate_card_number(self, value):
        # In production, use proper card validation
        if len(value.replace(' ', '')) < 13:
            raise serializers.ValidationError("Invalid card number.")
        return value

    def validate_expiry_date(self, value):
        # In production, use proper expiry validation
        try:
            month, year = value.split('/')
            month = int(month)
            year = int('20' + year) if len(year) == 2 else int(year)
            if month < 1 or month > 12:
                raise serializers.ValidationError("Invalid expiry month.")
        except (ValueError, IndexError):
            raise serializers.ValidationError("Invalid expiry date format. Use MM/YY.")
        return value

    def create(self, validated_data):
        user = self.context['request'].user
        validated_data['user'] = user

        # Process card details (simplified for demo)
        if 'card_number' in validated_data:
            card_number = validated_data.pop('card_number')
            validated_data['card_number_last4'] = card_number[-4:]

            # Determine card brand (simplified)
            if card_number.startswith('4'):
                validated_data['card_brand'] = 'Visa'
            elif card_number.startswith('5'):
                validated_data['card_brand'] = 'Mastercard'
            else:
                validated_data['card_brand'] = 'Unknown'

        if 'expiry_date' in validated_data:
            expiry_date = validated_data.pop('expiry_date')
            month, year = expiry_date.split('/')
            validated_data['expiry_month'] = int(month)
            validated_data['expiry_year'] = int('20' + year) if len(year) == 2 else int(year)

        # Remove sensitive fields
        validated_data.pop('cvv', None)

        return super().create(validated_data)


class UserActivitySerializer(serializers.ModelSerializer):
    activity_type_display = serializers.CharField(source='get_activity_type_display', read_only=True)

    class Meta:
        model = UserActivity
        fields = [
            'id', 'activity_type', 'activity_type_display', 'description',
            'ip_address', 'user_agent', 'created_at'
        ]
        read_only_fields = ['created_at']


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'profile']
        read_only_fields = ['id', 'username']