import yaml
from django.core.management.base import BaseCommand, CommandError
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission
from django.apps import apps

User = get_user_model()

class Command(BaseCommand):
    help = "Bootstrap Weblate groups, permissions, and users from a YAML file (idempotent)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--file",
            dest="file_path",
            default="/data/weblate/bootstrap.yaml",
            help="Path to YAML bootstrap file.",
        )
        parser.add_argument(
            "--default-password",
            dest="default_password",
            default=None,
            help="Default password for newly created users.",
        )

    def handle(self, *args, **options):
        file_path = options["file_path"]
        default_password = options["default_password"]

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                config = yaml.safe_load(f)
        except FileNotFoundError:
            raise CommandError(f"Bootstrap file not found: {file_path}")

        # ===========================
        # 1. 同步用户组 + 权限
        # ===========================
        groups_cfg = config.get("groups", {})

        for group_name, group_def in groups_cfg.items():
            group, _ = Group.objects.get_or_create(name=group_name)

            perms = group_def.get("permissions", [])
            group.permissions.clear()

            for perm_str in perms:
                try:
                    app_label, codename = perm_str.split(".")
                except ValueError:
                    self.stdout.write(
                        self.style.WARNING(
                            f"Invalid permission format '{perm_str}'. Should be 'app_label.codename'."
                        )
                    )
                    continue

                try:
                    perm = Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=codename,
                    )
                    group.permissions.add(perm)
                except Permission.DoesNotExist:
                    self.stdout.write(
                        self.style.WARNING(f"Permission not found: {perm_str}")
                    )

            group.save()
            self.stdout.write(self.style.SUCCESS(f"Updated group: {group_name}"))

        # ===========================
        # 2. 同步用户
        # ===========================
        users_cfg = config.get("users", [])

        for u in users_cfg:
            username = u.get("username")
            if not username:
                continue

            email = u.get("email", "")
            full_name = u.get("full_name", "")
            group_names = u.get("groups", [])

            user, created = User.objects.get_or_create(username=username)
            user.email = email
            if hasattr(user, "full_name"):
                user.full_name = full_name
            else:
                user.first_name = full_name

            if created:
                if default_password:
                    user.set_password(default_password)
                else:
                    user.set_unusable_password()

            user.save()

            # 设置组
            user.groups.clear()
            for g in group_names:
                group, _ = Group.objects.get_or_create(name=g)
                user.groups.add(group)

            action = "Created" if created else "Updated"
            self.stdout.write(self.style.SUCCESS(f"{action} user: {username}"))
