Quickstart
==========

After ``pip install pyreadline3`` nothing else is needed. The package puts a
module named ``readline`` into your environment; the first ``import
readline`` in a program connects the Python prompt functions to it.

At the interactive prompt
-------------------------

Start ``python`` (a version before 3.13, or any version with the environment
variable ``PYTHON_BASIC_REPL`` set; see :doc:`../guide/python-versions`).
The prompt now has:

* the arrow keys, Home, End and Delete, and the Emacs keys such as
  :kbd:`Ctrl-A` and :kbd:`Ctrl-K` (see :doc:`../guide/key-bindings`)
* the history of earlier lines, with :kbd:`Up` and :kbd:`Down`, and
  :kbd:`Ctrl-R` to search it
* tab completion of names, because Python's ``site`` module binds
  :kbd:`Tab` and installs the completer when it starts an interactive session

In your own program
-------------------

``input()`` uses the library once ``readline`` is imported:

.. code-block:: python

   import readline  # enables editing and history for input()

   readline.add_history("a line which can be recalled with the Up key")
   name = input("Name: ")

Tab completion for words of your own:

.. code-block:: python

   import readline

   WORDS = ["start", "status", "stop"]

   def complete(text, state):
       matches = [word for word in WORDS if word.startswith(text)]
       return matches[state] if state < len(matches) else None

   readline.set_completer(complete)
   readline.parse_and_bind("tab: complete")  # Tab is not bound by default
   command = input("> ")

The :ref:`library page <library-functions>` lists every function of the
module and says which functions of CPython's ``readline`` are missing.

Standard library modules
------------------------

``cmd.Cmd`` imports ``readline`` itself and binds :kbd:`Tab` for you, and
``pdb`` is built on ``cmd``, so both complete with the Tab key once the
package is installed. The ``code`` module (``code.interact``) reads through
``input()`` and so uses the line editing as well.
