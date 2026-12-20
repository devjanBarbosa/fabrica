"""Local execution checks. Delivery/range validation is not editorial approval."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent/'connectors/runtime_modules'))
import hashlib
import json
import threading
import re
from jsonschema import validators
from referencing import Registry
from referencing.exceptions import NoSuchResource


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


# Existing package resources, mapped to the output branches they describe.
BRANCHES = {
    'extrair-informacoes-vsl': {
        'references/blocos-e-microlead.md': ['blocos'],
        'references/mecanismos-e-tese.md': ['mecanismos', 'tese'],
        'references/conceito-nomes-loops-fascinations.md': ['nomes_chiclete', 'loops', 'conceitos', 'fascinations'],
        'references/historias-e-product-build-up.md': ['historias', 'personagens', 'product_build_up'],
        'references/oferta-close-e-visual.md': ['oferta', 'close', 'audiovisual'],
    },
    'pesquisar-e-consolidar-avatar': {
        'referencias/demografia-e-psicografia.md': ['avatar', 'achados', 'falas'],
        'referencias/clusters-e-compatibilidade.md': ['clusters', 'compatibilidades'],
        'referencias/recorrencia-tempo-e-primos.md': ['ocorrencias', 'evolucao', 'nichos_primos', 'mapa_vsl_clusters'],
        'referencias/fontes-coleta-e-cobertura.md': ['plano_de_coleta'],
    },
}


class SkillGuard:
    def __init__(self, root, persist):
        self.root = Path(root).resolve()
        self.persist = persist
        self.skills = {}
        self.reads = {}
        self.outputs = {}
        self.method_reads = {}
        # 1.0.50: where the method reads of this conversation are kept (a path, or a callable returning one), so that
        # a subagent or a later turn in another process also counts. None keeps them only in this process.
        self.method_store = None
        self.active = None
        self.lock = threading.RLock()

    def resource(self, entry, relative):
        base = (self.root / entry['caminho']).parent.resolve()
        p = (base / relative).resolve()
        if not p.is_relative_to(base) or not p.is_file():
            raise ValueError('Recurso fora do pacote ou indisponível: ' + relative)
        return p

    def record_read(self, p, text, start, end):
        with self.lock:
            p = str(Path(p).resolve())
            sha = digest(text)
            old = self.reads.get(p, {})
            ranges = old.get('ranges', []) if old.get('sha256') == sha else []
            ranges.append([max(0, start), min(len(text), end)])
            merged = []
            for a, b in sorted(ranges):
                if b < a:
                    continue
                if merged and a <= merged[-1][1]:
                    merged[-1][1] = max(b, merged[-1][1])
                else:
                    merged.append([a, b])
            self.reads[p] = {'sha256': sha, 'total': len(text), 'ranges': merged}
            self.snapshot()

    def snapshot(self):
        state = {'active_skill': self.active,
                 'skills': {k: {'version': v['entry']['version'], 'escopo': v['escopo'],
                                'required': v['required']} for k, v in self.skills.items()},
                 'reads': self.reads, 'outputs': self.outputs,
                 'limite': 'Leitura entregue e contrato estrutural; não prova compreensão ou qualidade editorial.'}
        if self.method_reads:
            state['leituras_do_metodo'] = self.method_reads
        self.persist(state)

    def declared_required(self, entry):
        """Honor explicit mandatory resource lines in legacy manifest-less packages."""
        text = (self.root / entry['caminho']).read_text(encoding='utf-8')
        inside = False
        paths = set()
        for line in text.splitlines():
            if line.startswith('## '):
                inside = bool(re.match(r'^## (?:[0-9.]+\s+)?Recursos\s*$', line, re.I))
                continue
            if not inside or not re.search(r'\bobrigat[óo]ri[oa]s?\b', line, re.I):
                continue
            # Optional/conditional resources remain a scope choice for the caller.
            if re.search(r'\b(?:opcional|quando|caso|somente se|apenas se|não obrigatório)\b', line, re.I):
                continue
            match = re.match(r'^\s*-\s+`([^`]+)`', line)
            if match:
                paths.add(match.group(1))
        return paths

    def load(self, entry, scope, selected, *, record_skill=True):
        with self.lock:
            from package_contract import verify_files
            verify_files(self.root / entry['caminho'], entry.get('manifest', {}))
            if not scope.strip() or selected is None:
                raise ValueError('Informe escopo e recursos_necessarios (caminhos relativos ao pacote; [] somente se nenhum ramo adicional se aplica). Consulte os recursos de listar_skills. Recursos obrigatórios entram automaticamente.')
            required = {'SKILL.md'}
            for r in entry.get('manifest', {}).get('resources', []):
                if r.get('required'):
                    required.add(r['path'])
            required.update(self.declared_required(entry))
            required.update(selected)
            for name in required:
                self.resource(entry, name)
            self.skills[entry['id']] = {'entry': entry, 'escopo': scope, 'required': sorted(required)}
            metodo = method_pieces(entry)
            if metodo is not None:
                self.skills[entry['id']]['metodo'] = metodo
            self.active = entry['id']
            p = self.root / entry['caminho']
            text = p.read_text(encoding='utf-8')
            if record_skill:
                self.record_read(p, text, 0, len(text))
            else:
                self.snapshot()
            json_instruction = 'Leia integralmente os recursos. Antes da ficha concluída, chame salvar_resultado_estruturado com o mesmo nome_arquivo e conteudo_markdown exato. Use parcial para preservar trabalho incompleto. Escolha a especialista correta para cada etapa; planejamento não substitui execução.'
            if metodo is not None and self.schema(entry) is None:
                # 1.0.50: a skill that delivers a document (no output_schema) and reads the method from the server.
                return {'escopo': scope, 'leituras_obrigatorias': sorted(required), 'pecas_do_metodo': metodo,
                        'instrucao': 'Leia integralmente os recursos com ler_arquivo e cada peça do método com consultar_metodo. '
                                     'Esta skill entrega documento: salve com salvar_artefato (parcial enquanto falta algo). '
                                     'A conclusão exige todas as leituras e peças consultadas nesta execução.'}
            if metodo is not None:
                # 1.0.50: a JSON-contract skill that also reads method pieces: same JSON path, plus those reads.
                return {'escopo': scope, 'leituras_obrigatorias': sorted(required), 'pecas_do_metodo': metodo,
                        'instrucao': json_instruction + ' Consulte também cada peça de pecas_do_metodo com consultar_metodo antes de validar.'}
            return {'escopo': scope, 'leituras_obrigatorias': sorted(required), 'instrucao': json_instruction}

    def context(self, skill_id):
        sid = skill_id or self.active
        if sid not in self.skills:
            raise ValueError('Carregue a skill desta entrega com carregar_skill_v2, declarando escopo e recursos necessários.')
        return sid, self.skills[sid]

    def require_reads(self, ctx, extra=()):
        entry = ctx['entry']
        missing = []
        for relative in sorted(set(ctx['required']) | set(extra)):
            p = self.resource(entry, relative)
            text = p.read_text(encoding='utf-8')
            receipt = self.reads.get(str(p), {})
            if receipt.get('sha256') != digest(text) or receipt.get('ranges') != [[0, len(text)]]:
                missing.append(str(p.relative_to(self.root)))
        if missing:
            raise ValueError('Leituras integrais pendentes ou alteradas: ' + ', '.join(missing))
        pending = [p for p in ctx.get('metodo') or [] if p not in self.all_method_reads()] if ctx.get('metodo') else []
        if pending:
            raise ValueError('Peças do método ainda não consultadas nesta execução (use consultar_metodo): ' + ', '.join(pending))

    def record_method(self, piece, text, version=None):
        """1.0.50: a method piece delivered by consultar_metodo (served by the access server, never a local file)."""
        with self.lock:
            self.method_reads[str(piece)] = {'sha256': digest(text or ''), 'versao': version, 'total': len(text or '')}
            store = self._method_store()
            if store:
                import os
                import tempfile
                import portable_lock
                store.parent.mkdir(parents=True, exist_ok=True)
                with store.with_suffix('.lock').open('a') as lock:
                    portable_lock.flock(lock, portable_lock.LOCK_EX)
                    try:
                        saved = self._read_store(store)
                        saved[str(piece)] = self.method_reads[str(piece)]
                        fd, name = tempfile.mkstemp(prefix=store.name + '-', suffix='.tmp', dir=store.parent)
                        with os.fdopen(fd, 'w', encoding='utf-8') as f:
                            json.dump(saved, f, ensure_ascii=False)
                        os.replace(name, store)
                    finally:
                        portable_lock.flock(lock, portable_lock.LOCK_UN)
            self.snapshot()

    def _method_store(self):
        try:
            store = self.method_store() if callable(self.method_store) else self.method_store
        except Exception:
            return None
        return Path(store) if store else None

    @staticmethod
    def _read_store(store):
        try:
            saved = json.loads(Path(store).read_text(encoding='utf-8'))
            return saved if isinstance(saved, dict) else {}
        except (OSError, ValueError):
            return {}

    def all_method_reads(self):
        """This process's method reads plus the ones recorded for the conversation by other processes (subagents, turns)."""
        store = self._method_store()
        return {**(self._read_store(store) if store else {}), **self.method_reads}

    def schema(self, entry):
        schema = entry.get('manifest', {}).get('output_schema')
        if isinstance(schema, str):
            return json.loads(self.resource(entry, schema).read_text(encoding='utf-8'))
        if isinstance(schema, dict):
            return schema
        p = (self.root / entry['caminho']).parent / 'schemas/saida.schema.json'
        return json.loads(p.read_text(encoding='utf-8')) if p.exists() else None

    def validate_output(self, name, result, markdown, skill_id=None, todos=False):
        with self.lock:
            if not isinstance(result, dict):
                raise ValueError('Resultado estruturado deve ser um objeto JSON, conforme o contrato da skill.')
            try:
                result_json = json.dumps(result, sort_keys=True, ensure_ascii=False, allow_nan=False)
            except (TypeError, ValueError) as exc:
                raise ValueError('Resultado estruturado deve conter somente valores JSON válidos; números precisam ser finitos.') from exc
            sid, ctx = self.context(skill_id)
            entry = ctx['entry']
            if not isinstance(markdown, str) or not markdown.strip():
                raise ValueError('Inclua conteudo_markdown exato para vincular contrato e ficha legível.')
            branches = [path for path, fields in BRANCHES.get(sid, {}).items()
                        if any(result.get(field) for field in fields)]
            ad_v2 = sid == 'extrair-informacoes-anuncios' and tuple(int(x) for x in entry['version'].split('.')[:2]) >= (1, 3)
            if ad_v2:
                from connectors.ad_extraction_contract import resources
                branches = sorted(set(branches) | set(resources(result)))
            self.require_reads(ctx, branches)
            schema = self.schema(entry)
            if schema:
                cls = validators.validator_for(schema)
                cls.check_schema(schema)
                def reject_remote(uri):
                    raise NoSuchResource(ref=uri)
                errors = sorted(cls(schema, registry=Registry(retrieve=reject_remote)).iter_errors(result), key=lambda e: str(e.path))
                if errors and todos:
                    raise SchemaErrors(describe_errors(errors), fillable_skeleton(schema, errors))
                if errors:
                    raise ValueError('Saída fora do schema: ' + '; '.join(
                        f"{'/'.join(map(str, e.path)) or '/'}: {e.message}" for e in errors[:5]))
            from method_decisions import validate_method_decisions
            validate_method_decisions(sid, result)
            if ad_v2:
                from connectors.ad_extraction_contract import validate
                validate(result, markdown)
            proof = {'skill_id': sid, 'skill_version': entry['version'],
                     'schema_sha256': digest(json.dumps(schema, sort_keys=True, ensure_ascii=False)),
                     'markdown_sha256': digest(markdown),
                     'result_sha256': digest(result_json),
                     'schema_validated': bool(schema), 'required_branches': branches,
                     'estado': result.get('estado'),
                     'status': result.get('status'),
                     'reads_sha256': {str(p): digest(p.read_text(encoding='utf-8')) for p in
                                      [self.resource(entry, r) for r in set(ctx['required']) | set(branches)]}}
            self.outputs[name] = proof
            self.snapshot()
            return proof

    def before_save(self, name, text, status, skill_id=None):
        with self.lock:
            if status == 'parcial':
                return {'verificado': False, 'motivo': 'checkpoint parcial; não é aprovação metodológica'}
            if status != 'concluido':
                raise ValueError('Use estado=parcial ou concluido; conclusão exige contrato e leituras.')
            sid, ctx = self.context(skill_id)
            if 'metodo' in ctx and self.schema(ctx['entry']) is None:
                # 1.0.50: a document skill has no JSON contract; completion requires its package reads and method pieces.
                self.require_reads(ctx)
                return {'skill_id': sid, 'skill_version': ctx['entry']['version'], 'documento': True,
                        'markdown_sha256': digest(text), 'pecas_do_metodo': sorted(ctx['metodo'])}
            proof = self.outputs.get(name)
            if not proof or proof['skill_id'] != sid or proof['markdown_sha256'] != digest(text):
                raise ValueError('Valide esta versão exata com salvar_resultado_estruturado antes de concluir; checkpoints podem ser salvos como parcial.')
            schema_sha = digest(json.dumps(self.schema(ctx['entry']), sort_keys=True, ensure_ascii=False))
            if proof.get('skill_version') != ctx['entry']['version'] or proof.get('schema_sha256') != schema_sha:
                raise ValueError('A versão ou o contrato da skill mudou após a validação; valide novamente esta entrega.')
            # Older methods use `status`; newer contracts use `estado`.
            # Neither field may hide an explicit incomplete delivery in the other.
            pending = {'parcial', 'aguardando_insumo', 'aguardando_autorizacao', 'bloqueada_capacidade'}
            if any(isinstance(proof.get(key), str) and proof[key].strip().casefold() in pending
                   for key in ('estado', 'status')):
                raise ValueError('O resultado declara pendência; salve a ficha como parcial.')
            self.require_reads(ctx, proof['required_branches'])
            for path, sha in proof['reads_sha256'].items():
                if digest(Path(path).read_text(encoding='utf-8')) != sha:
                    raise ValueError('O método mudou após a validação; releia e valide novamente.')
            return proof


# --- 1.0.50 -----------------------------------------------------------------------------------------------------------

def method_pieces(entry):
    """The method pieces a 2.0.0 skill must consult (`"metodo"` in the manifest); None for the 1.0.49 packages."""
    pieces = entry.get('manifest', {}).get('metodo')
    if not isinstance(pieces, list):
        return None
    return sorted({p for p in pieces if isinstance(p, str) and p.strip()})


class SchemaErrors(ValueError):
    """Every schema error at once (salvamento_por_partes), with the field names and a fillable skeleton."""
    def __init__(self, errors, skeleton):
        self.erros = errors
        self.esqueleto = skeleton
        super().__init__('Saída fora do schema: ' + '; '.join(f"{e['campo']}: {e['problema']}" for e in errors))


_MESSAGES = {
    'required': 'campo obrigatório ausente', 'type': 'tipo esperado: {v}', 'enum': 'valor fora da lista: {v}',
    'const': 'valor esperado: {v}', 'minLength': 'texto vazio ou curto demais (mínimo {v})', 'minItems': 'lista com menos de {v} itens',
    'maxItems': 'lista com mais de {v} itens', 'additionalProperties': 'campo não previsto no contrato',
    'pattern': 'formato esperado: {v}', 'minimum': 'valor mínimo: {v}', 'maximum': 'valor máximo: {v}',
}


def _pointer(path):
    return '/'.join(map(str, path)) or '/'


def describe_errors(errors):
    out = []
    for e in errors:
        base = list(e.path)
        if e.validator == 'required':
            missing = re.findall(r"'([^']+)' is a required property", e.message)
            for field in missing or ['?']:
                out.append({'campo': _pointer(base + [field]), 'problema': _MESSAGES['required']})
            continue
        if e.validator == 'additionalProperties' and isinstance(e.instance, dict):
            allowed = sorted((e.schema.get('properties') or {}).keys()) if isinstance(e.schema, dict) else []
            extra = [k for k in e.instance if k not in allowed and not any(re.search(p, k) for p in (e.schema.get('patternProperties') or {}))]
            import difflib
            for field in extra or ['?']:
                near = difflib.get_close_matches(field, allowed, n=1)
                out.append({'campo': _pointer(base + [field]), 'problema': _MESSAGES['additionalProperties'],
                            **({'nome_certo': _pointer(base + [near[0]])} if near else {}), 'campos_previstos': allowed})
            continue
        template = _MESSAGES.get(e.validator)
        value = e.validator_value
        if isinstance(value, (list, dict)):
            value = json.dumps(value, ensure_ascii=False)[:300]
        out.append({'campo': _pointer(base), 'problema': template.format(v=value) if template else e.message[:300]})
    return out


def _resolve(schema, sub, depth=0):
    if not isinstance(sub, dict) or depth > 8:
        return sub if isinstance(sub, dict) else {}
    ref = sub.get('$ref')
    if isinstance(ref, str) and ref.startswith('#/'):
        node = schema
        for part in ref[2:].split('/'):
            node = node.get(part, {}) if isinstance(node, dict) else {}
        return _resolve(schema, node, depth + 1)
    for key in ('allOf', 'anyOf', 'oneOf'):
        if isinstance(sub.get(key), list) and sub[key] and 'type' not in sub and 'properties' not in sub:
            return _resolve(schema, sub[key][0], depth + 1)
    return sub


def _template(schema, sub, depth=0):
    sub = _resolve(schema, sub)
    if 'const' in sub:
        return sub['const']
    if isinstance(sub.get('enum'), list) and sub['enum']:
        return sub['enum'][0]
    kind = sub.get('type')
    if isinstance(kind, list):
        kind = next((k for k in kind if k != 'null'), kind[0] if kind else None)
    if kind == 'object' or (kind is None and 'properties' in sub):
        if depth > 6:
            return {}
        props = sub.get('properties') or {}
        return {k: _template(schema, props.get(k, {}), depth + 1) for k in sub.get('required') or []}
    if kind == 'array':
        return []
    if kind in ('integer', 'number'):
        return 0
    if kind == 'boolean':
        return False
    if kind == 'null':
        return None
    return ''


def fillable_skeleton(schema, errors):
    """A value to fill for each missing required field (keyed by the field path)."""
    skeleton = {}
    for e in errors:
        if e.validator != 'required':
            continue
        sub = _resolve(schema, e.schema if isinstance(e.schema, dict) else {})
        for field in re.findall(r"'([^']+)' is a required property", e.message):
            skeleton[_pointer(list(e.path) + [field])] = _template(schema, (sub.get('properties') or {}).get(field, {}))
    return skeleton
