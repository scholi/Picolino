class Command:
    """Base command: override run(self, params) -> dict"""
    def run(self, params):
        return {"status": "error", "error": "not_implemented"}
    
_REG = {}
_LOADED = False

def get(name):
    """Retrieve registered Command handler by name, or None."""
    global _LOADED, _REG
    if not _LOADED:
        # Auto-load commands if not already loaded
        load_commands()
        _LOADED = True
    return _REG.get(name)

def command(name):
    """Decorator: registers a Command subclass for 'name'."""
    def wrap(cls):
        _REG[name] = cls()
        return cls
    return wrap

def load_commands():
    """Load all command modules from the commands directory."""
    try:
        import os
        files = os.listdir("commands")
        for fname in files:
            if fname.endswith('.py') and not fname.startswith('_'):
                modname = fname[:-3]  # Remove .py extension
                try:
                    __import__(f"commands.{modname}")
                except ImportError:
                    pass  # Skip files that can't be imported
                except Exception as e:
                    print(f"Error importing {modname}", e)
    except (ImportError, OSError):
        pass  # Continue if directory listing fails