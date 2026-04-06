from django.core.management.base import BaseCommand
from django.db import connection, transaction
from datetime import datetime
from decimal import Decimal, InvalidOperation

class Command(BaseCommand):
    help = 'Normaliza vl_parc (text -> numeric) e popula dt_emi_date a partir de dt_emi (dd/mm/YYYY).'

    def _normalize_vl_parc_db(self):
        cur = connection.cursor()
        cur.execute("SELECT id, vl_parc FROM titulos_titulo WHERE typeof(vl_parc) = 'text'")
        rows = cur.fetchall()
        updated = 0
        for pk, raw in rows:
            if raw is None:
                continue
            s = str(raw).strip()
            s_norm = s.replace('.', '').replace(',', '.')
            try:
                d = Decimal(s_norm)
            except (InvalidOperation, ValueError):
                self.stdout.write(self.style.WARNING(f"Não conseguiu parsear vl_parc id={pk!r} raw={raw!r} — pula"))
                continue
            val = str(d)  # ex: "1234.56"
            sql = f"UPDATE titulos_titulo SET vl_parc = {val} WHERE id = {int(pk)}"
            cur.execute(sql)
            updated += 1
        return updated

    def _backfill_dt_emi_date(self):
        cur = connection.cursor()
        cur.execute("SELECT id, dt_emi FROM titulos_titulo")
        rows = cur.fetchall()
        updated = 0
        for pk, dt_emi in rows:
            if not dt_emi:
                continue
            s = str(dt_emi).strip()
            parsed = None
            for fmt in ('%d/%m/%Y', '%d-%m-%Y', '%Y-%m-%d'):
                try:
                    parsed_dt = datetime.strptime(s, fmt).date()
                    parsed = parsed_dt.isoformat()  # 'YYYY-MM-DD'
                    break
                except Exception:
                    pass
            if not parsed:
                self.stdout.write(self.style.WARNING(f"Não parseou dt_emi id={pk} dt_emi={dt_emi!r}"))
                continue

            # busca dt_emi_date atual (evita passar params que quebram o debug_sql)
            cur.execute(f"SELECT dt_emi_date FROM titulos_titulo WHERE id = {int(pk)}")
            cur_dt = cur.fetchone()[0]
            if cur_dt is None or str(cur_dt) != parsed:
                # atualiza usando literal (entre aspas simples)
                cur.execute(f"UPDATE titulos_titulo SET dt_emi_date = '{parsed}' WHERE id = {int(pk)}")
                updated += 1
        return updated

    def handle(self, *args, **options):
        self.stdout.write("=== Iniciando backfill/normalização (faça backup antes!) ===")

        with transaction.atomic():
            self.stdout.write("Normalizando vl_parc (valores text -> numeric)...")
            try:
                n1 = self._normalize_vl_parc_db()
                self.stdout.write(self.style.SUCCESS(f"vl_parc normalizados: {n1}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Erro ao normalizar vl_parc: {e}"))
                raise

            self.stdout.write("Populando dt_emi_date a partir de dt_emi...")
            try:
                n2 = self._backfill_dt_emi_date()
                self.stdout.write(self.style.SUCCESS(f"dt_emi_date atualizados: {n2}"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Erro ao popular dt_emi_date: {e}"))
                raise

        self.stdout.write(self.style.SUCCESS("Concluído."))