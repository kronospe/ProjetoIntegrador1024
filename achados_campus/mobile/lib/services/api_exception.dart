import 'package:dio/dio.dart';
import 'package:flutter/foundation.dart';

class ApiException implements Exception {
  final String message;
  final Map<String, String> fieldErrors;
  final int? statusCode;

  const ApiException(this.message, {this.fieldErrors = const {}, this.statusCode});

  @override
  String toString() => message;

  static String _flat(dynamic v) {
    if (v is List) return v.map(_flat).join(' ');
    if (v is Map) return v.values.map(_flat).join(' ');
    return v.toString();
  }

  /// Detalhe técnico (URL e tipo do erro), só em modo debug.
  static String _detalhe(DioException e) {
    if (!kDebugMode) return '';
    final tipo = e.type.name;
    return '\n[debug] $tipo → ${e.requestOptions.method} ${e.requestOptions.uri}';
  }

  /// Converte qualquer erro (Dio, timeout, JSON inesperado) em uma mensagem amigável.
  static ApiException from(Object e) {
    if (e is ApiException) return e;

    if (e is DioException) {
      final res = e.response;

      // --- sem resposta do servidor -------------------------------------
      if (res == null) {
        switch (e.type) {
          case DioExceptionType.connectionTimeout:
          case DioExceptionType.sendTimeout:
          case DioExceptionType.receiveTimeout:
            return ApiException(
                'O servidor demorou demais para responder. Tente novamente.${_detalhe(e)}');
          case DioExceptionType.badCertificate:
            return ApiException(
                'Certificado de segurança do servidor inválido.${_detalhe(e)}');
          default:
            return ApiException(
                'Não foi possível conectar ao servidor. Verifique sua internet.${_detalhe(e)}');
        }
      }

      // --- resposta que não é JSON (ex.: página de login do Vercel) ------
      final data = res.data;
      if (data is String) {
        final html = data.toLowerCase().contains('<html');
        return ApiException(
          html
              ? 'O servidor devolveu uma página da web em vez de dados (status ${res.statusCode}). '
                  'Se o servidor está no Vercel, verifique se a Deployment Protection está desligada.'
              : 'Resposta inesperada do servidor (status ${res.statusCode}).',
          statusCode: res.statusCode,
        );
      }

      // --- resposta JSON com erro ----------------------------------------
      if (data is Map) {
        String? geral;
        final campos = <String, String>{};
        data.forEach((k, v) {
          final msg = _flat(v);
          if (k == 'detail' || k == 'non_field_errors') {
            geral = msg;
          } else if (k != 'code') {
            campos[k.toString()] = msg;
          }
        });
        return ApiException(
          geral ?? (campos.isNotEmpty ? campos.values.first : 'Erro ${res.statusCode}'),
          fieldErrors: campos,
          statusCode: res.statusCode,
        );
      }
      return ApiException('Erro ${res.statusCode} no servidor.', statusCode: res.statusCode);
    }

    // JSON em formato diferente do esperado (ex.: HTML tratado como dados)
    if (e is TypeError || e is FormatException) {
      return const ApiException(
          'Resposta inesperada do servidor. Verifique se a URL da API está correta '
          'e se o servidor não está protegido por login.');
    }
    return const ApiException('Algo deu errado. Tente novamente.');
  }
}
