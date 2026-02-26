# 本地werkzeug兼容层
import sys
import os

# 尝试从多个位置导入werkzeug
try:
    from werkzeug.local import LocalProxy
except ImportError:
    # 如果找不到werkzeug，添加可能的路径
    possible_paths = [
        r'D:\Programs\Python\Python311\Lib\site-packages',
        os.path.expanduser(r'~\AppData\Roaming\Python\Python311\site-packages'),
        os.path.expanduser(r'~\AppData\Local\Programs\Python\Python311\Lib\site-packages'),
    ]
    for path in possible_paths:
        if path not in sys.path and os.path.exists(path):
            sys.path.insert(0, path)
    
    try:
        from werkzeug.local import LocalProxy
    except ImportError:
        # 创建一个最小化的LocalProxy实现
        class LocalProxy:
            def __init__(self, local, name=None):
                object.__setattr__(self, '_LocalProxy__local', local)
                object.__setattr__(self, '__name__', name)
            
            def _get_current_object(self):
                if not hasattr(self._LocalProxy__local, '__release_local__'):
                    return self._LocalProxy__local()
                try:
                    return getattr(self._LocalProxy__local, self.__name__)
                except AttributeError:
                    raise RuntimeError('no object bound to %s' % self.__name__)
            
            @property
            def __dict__(self):
                try:
                    return self._get_current_object().__dict__
                except RuntimeError:
                    raise AttributeError('__dict__')
            
            def __repr__(self):
                try:
                    obj = self._get_current_object()
                except RuntimeError:
                    return '<%s unbound>' % self.__class__.__name__
                return repr(obj)
            
            def __bool__(self):
                try:
                    return bool(self._get_current_object())
                except RuntimeError:
                    return False
            
            def __getattr__(self, name):
                if name == '__members__':
                    return dir(self._get_current_object())
                return getattr(self._get_current_object(), name)
            
            def __setattr__(self, name, value):
                setattr(self._get_current_object(), name, value)
            
            def __delattr__(self, name):
                delattr(self._get_current_object(), name)
            
            def __getitem__(self, key):
                return self._get_current_object()[key]
            
            def __setitem__(self, key, value):
                self._get_current_object()[key] = value
            
            def __delitem__(self, key):
                del self._get_current_object()[key]
