from django.shortcuts import render, redirect
from django.contrib import messages
from django.conf import settings
from bson.objectid import ObjectId
from datetime import datetime

# Connect to MongoDB collection
col = settings.MONGO_DB['bookmarks']


def make_bookmark(b):
    """Convert a MongoDB document to a safe dict for templates."""
    return {
        'bid':         str(b['_id']),
        'title':       b.get('title', ''),
        'url':         b.get('url', ''),
        'description': b.get('description', ''),
        'tags':        b.get('tags', ''),
        'tags_list':   [t.strip() for t in b.get('tags', '').split(',') if t.strip()],
        'created_at':  b.get('created_at', ''),
    }


# ── List / Home ──────────────────────────────────────────────
def bookmark_list(request):
    search = request.GET.get('search', '').strip()

    if search:
        results = col.find({'$or': [
            {'title':       {'$regex': search, '$options': 'i'}},
            {'tags':        {'$regex': search, '$options': 'i'}},
            {'description': {'$regex': search, '$options': 'i'}},
        ]})
    else:
        results = col.find()

    bookmarks = [make_bookmark(b) for b in results]

    return render(request, 'bookmarks/bookmark_list.html', {
        'bookmarks': bookmarks,
        'search':    search,
        'total':     len(bookmarks),
    })


# ── Add ───────────────────────────────────────────────────────
def bookmark_add(request):
    if request.method == 'POST':
        title       = request.POST.get('title', '').strip()
        url         = request.POST.get('url', '').strip()
        description = request.POST.get('description', '').strip()
        tags        = request.POST.get('tags', '').strip()

        if title and url:
            col.insert_one({
                'title':       title,
                'url':         url,
                'description': description,
                'tags':        tags,
                'created_at':  datetime.now(),
            })
            messages.success(request, 'Bookmark added successfully!')
            return redirect('bookmark_list')
        else:
            messages.error(request, 'Title and URL are required.')

    return render(request, 'bookmarks/bookmark_form.html', {
        'action':   'Add New Bookmark',
        'bookmark': {},
    })


# ── Detail ────────────────────────────────────────────────────
def bookmark_detail(request, bid):
    doc = col.find_one({'_id': ObjectId(bid)})
    if not doc:
        return redirect('bookmark_list')
    return render(request, 'bookmarks/bookmark_detail.html', {
        'bookmark': make_bookmark(doc),
    })


# ── Edit ──────────────────────────────────────────────────────
def bookmark_edit(request, bid):
    doc = col.find_one({'_id': ObjectId(bid)})
    if not doc:
        return redirect('bookmark_list')

    if request.method == 'POST':
        title       = request.POST.get('title', '').strip()
        url         = request.POST.get('url', '').strip()
        description = request.POST.get('description', '').strip()
        tags        = request.POST.get('tags', '').strip()

        col.update_one(
            {'_id': ObjectId(bid)},
            {'$set': {'title': title, 'url': url,
                      'description': description, 'tags': tags}}
        )
        messages.success(request, 'Bookmark updated!')
        return redirect('bookmark_list')

    return render(request, 'bookmarks/bookmark_form.html', {
        'action':   'Edit Bookmark',
        'bookmark': make_bookmark(doc),
    })


# ── Delete ────────────────────────────────────────────────────
def bookmark_delete(request, bid):
    doc = col.find_one({'_id': ObjectId(bid)})
    if not doc:
        return redirect('bookmark_list')

    bookmark = make_bookmark(doc)

    if request.method == 'POST':
        col.delete_one({'_id': ObjectId(bid)})
        messages.success(request, f'"{bookmark["title"]}" was deleted.')
        return redirect('bookmark_list')

    return render(request, 'bookmarks/bookmark_confirm_delete.html', {
        'bookmark': bookmark,
    })
