import 'package:flutter/services.dart';
import 'package:material_ui/material_ui.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';

import '../core/telefone.dart';
import '../core/theme.dart';
import '../services/api_exception.dart';
import '../state/providers.dart';
import '../widgets/common.dart';

class CadastroScreen extends ConsumerStatefulWidget {
  const CadastroScreen({super.key});

  @override
  ConsumerState<CadastroScreen> createState() => _CadastroScreenState();
}

class _CadastroScreenState extends ConsumerState<CadastroScreen> {
  final _nome = TextEditingController();
  final _email = TextEditingController();
  final _telefone = TextEditingController();
  final _matricula = TextEditingController();
  final _senha = TextEditingController();
  final _confirmar = TextEditingController();
  String? _curso;
  bool _enviando = false;
  String? _erroGeral;
  Map<String, String> _erros = {};

  @override
  void dispose() {
    _nome.dispose();
    _email.dispose();
    _telefone.dispose();
    _matricula.dispose();
    _senha.dispose();
    _confirmar.dispose();
    super.dispose();
  }

  Future<void> _criar() async {
    // validação local (o servidor valida de novo)
    final erros = <String, String>{};
    if (_nome.text.trim().isEmpty) erros['nome'] = 'Informe seu nome.';
    if (!_email.text.contains('@')) erros['email'] = 'E-mail inválido.';
    final tel = soDigitos(_telefone.text);
    if (tel.isEmpty) {
      erros['telefone'] = 'Telefone obrigatório.';
    } else if (tel.length < 10) {
      erros['telefone'] = 'Telefone incompleto. Use DDD + número.';
    }
    final mat = int.tryParse(_matricula.text.trim());
    if (mat == null) erros['matricula'] = 'Informe a matrícula (somente números).';
    if (_curso == null) erros['curso'] = 'Selecione seu curso.';
    if (_senha.text.length < 8) erros['senha'] = 'Mínimo de 8 caracteres.';
    if (_senha.text != _confirmar.text) erros['confirmar_senha'] = 'As senhas não coincidem.';
    if (erros.isNotEmpty) {
      setState(() {
        _erros = erros;
        _erroGeral = null;
      });
      return;
    }

    setState(() {
      _enviando = true;
      _erros = {};
      _erroGeral = null;
    });
    try {
      await ref.read(authProvider.notifier).cadastro(
            nome: _nome.text,
            email: _email.text,
            senha: _senha.text,
            confirmar: _confirmar.text,
            telefone: _telefone.text,
            matricula: mat!,
            curso: _curso!,
          );
      if (mounted) {
        context.go('/itens'); // página principal
        mostrarSnack(context, 'Conta criada com sucesso!');
      }
    } on ApiException catch (e) {
      if (mounted) {
        setState(() {
          _erros = e.fieldErrors;
          _erroGeral = e.fieldErrors.isEmpty ? e.message : null;
        });
      }
    } finally {
      if (mounted) setState(() => _enviando = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final opcoesAsync = ref.watch(opcoesProvider);
    final cursos = opcoesAsync.valueOrNull?.cursos ?? const <String>[];

    return Scaffold(
      appBar: AppBar(title: const Text('Criar conta')),
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: Column(crossAxisAlignment: CrossAxisAlignment.stretch, children: [
                TextField(
                  controller: _nome,
                  textCapitalization: TextCapitalization.words,
                  decoration: campoDeco('Nome completo', erro: _erros['nome']),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _email,
                  keyboardType: TextInputType.emailAddress,
                  decoration: campoDeco('E-mail', erro: _erros['email']),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _telefone,
                  keyboardType: TextInputType.phone,
                  inputFormatters: [TelefoneFormatter()],
                  maxLength: 15,
                  decoration:
                      campoDeco('Telefone', erro: _erros['telefone'], dica: '(81) 99999-9999'),
                ),
                const SizedBox(height: 4),
                TextField(
                  controller: _matricula,
                  keyboardType: TextInputType.number,
                  inputFormatters: [FilteringTextInputFormatter.digitsOnly],
                  decoration: campoDeco('Matrícula', erro: _erros['matricula']),
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  initialValue: _curso,
                  decoration: campoDeco('Curso', erro: _erros['curso']),
                  items: cursos
                      .map((c) => DropdownMenuItem(value: c, child: Text(c)))
                      .toList(),
                  onChanged: (v) => setState(() => _curso = v),
                ),
                if (opcoesAsync.hasError)
                  Align(
                    alignment: Alignment.centerLeft,
                    child: TextButton.icon(
                      onPressed: () => ref.invalidate(opcoesProvider),
                      icon: const Icon(Icons.refresh, size: 16),
                      label: const Text('Não foi possível carregar os cursos. Tentar de novo'),
                    ),
                  ),
                const SizedBox(height: 12),
                TextField(
                  controller: _senha,
                  obscureText: true,
                  decoration: campoDeco('Senha (mín. 8 caracteres)', erro: _erros['senha']),
                ),
                const SizedBox(height: 12),
                TextField(
                  controller: _confirmar,
                  obscureText: true,
                  onSubmitted: (_) => _criar(),
                  decoration: campoDeco('Confirmar senha', erro: _erros['confirmar_senha']),
                ),
                if (_erroGeral != null) ...[
                  const SizedBox(height: 12),
                  Text(_erroGeral!, style: const TextStyle(color: AppColors.red)),
                ],
                const SizedBox(height: 20),
                FilledButton(
                  onPressed: _enviando ? null : _criar,
                  style: FilledButton.styleFrom(minimumSize: const Size.fromHeight(48)),
                  child: _enviando
                      ? const SizedBox(
                          width: 20, height: 20, child: CircularProgressIndicator(strokeWidth: 2))
                      : const Text('Criar conta'),
                ),
              ]),
            ),
          ),
        ),
      ),
    );
  }
}
