from django.contrib import admin
from .models import Sponsorisation, Partenaire, Programme, PartenaireDocument

class DocumentInline(admin.TabularInline):
    model = PartenaireDocument
    extra = 0
    readonly_fields = ('verifie_par', 'verifie_le')

@admin.register(Partenaire)
class PartenaireAdmin(admin.ModelAdmin):
    list_display = ('nom_structure', 'type_structure', 'statut', 'contact', 'cree_le')
    list_filter = ('statut', 'type_structure')
    search_fields = ('nom_structure', 'email', 'contact', 'numero_enregistrement')
    inlines = [DocumentInline]
    actions = ['valider']

    @admin.action(description='Valider les partenaires sélectionnés')
    def valider(self, request, queryset):
        for p in queryset.exclude(statut='valide'):
            p.statut = 'valide'
            p.save()                       # déclenche le message, l'e-mail et le push

admin.site.register(Sponsorisation)
admin.site.register(Programme)