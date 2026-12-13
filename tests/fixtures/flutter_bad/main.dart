import 'package:flutter/material.dart';

ThemeData legacyTheme() => ThemeData(
  useMaterial3: false,
  primarySwatch: Colors.purple,
);

Widget legacyAction() => RaisedButton(
  onPressed: () {},
  child: const Text('Submit'),
);
