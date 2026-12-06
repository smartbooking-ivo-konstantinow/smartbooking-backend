from django.contrib.auth import password_validation
from rest_framework import serializers

from .models import Usuario


class RegistroSerializer(serializers.ModelSerializer):

    class Meta:
        model = Usuario
        fields = ('email', 'password', 'first_name', 'last_name')
        extra_kwargs = {
            'password': {'write_only': True},
            'first_name': {'required': True, 'allow_blank': False},
            'last_name': {'required': True, 'allow_blank': False},
    }  

    def validate_password(self, value):
        password_validation.validate_password(value)
        return value

    def create(self, validated_data):
        return Usuario.objects.create_user(**validated_data)
    
    
class PerfilSerializer(serializers.ModelSerializer):

    class Meta:
        model = Usuario
        fields = ('id', 'email', 'first_name', 'last_name', 'rol')
        read_only_fields = ('id', 'email', 'rol')
        extra_kwargs = {
            'first_name': {'allow_blank': False},
            'last_name': {'allow_blank': False},
        }
    


class UsuarioAdminSerializer(serializers.ModelSerializer):

    class Meta:
        model = Usuario
        fields = ('id', 'email', 'first_name', 'last_name', 'rol', 'is_active')
        read_only_fields = ('id', 'email', 'first_name', 'last_name')

    def validate(self, data):
        admin = self.context['request'].user
        if self.instance == admin:
            if data.get('is_active') is False:
                raise serializers.ValidationError(
                    {'is_active': 'No podés desactivar tu propia cuenta.'}
                )
            if 'rol' in data and data['rol'] != admin.rol:
                raise serializers.ValidationError(
                    {'rol': 'No podés cambiar tu propio rol.'}
                )
        return data