from django.contrib import admin

from .models import Author, Book, Credit, Genre


class CreditInline(admin.TabularInline):
    model = Credit
    extra = 1
    autocomplete_fields = ['author']


@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    list_display = ('title', 'published_year', 'rating', 'readers')
    list_filter = ('genres',)
    search_fields = ('title', 'authors__name')
    filter_horizontal = ('genres',)
    inlines = [CreditInline]


@admin.register(Author)
class AuthorAdmin(admin.ModelAdmin):
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    prepopulated_fields = {'slug': ('name',)}
