# slot-fantasy

슬롯이 도는 어두운 판타지 방치형 RPG. Godot 4.7.2, GDScript.

```bash
godot --path .                                         # 게임 실행
godot --headless --path . -s addons/gut/gut_cmdln.gd   # 테스트
godot --headless --path . --export-debug Android       # 안드로이드 APK → build/slot-fantasy.apk
```

APK를 만들려면 Godot 안드로이드 내보내기 템플릿, Android SDK, JDK 17 이상이 필요하고, Godot 에디터 설정에 SDK와 JDK 경로를 지정해야 한다.

진행 상황은 Godot 사용자 폴더의 `save.cfg`에 저장된다(윈도우는 `%APPDATA%\Godot\app_userdata\Slot Fantasy`). 처음부터 다시 하려면 이 파일을 지운다. 능력치와 강화 수치는 [design/character_upgrade.md](design/character_upgrade.md)에 정리되어 있다.

테스트용 빌드에서는 캐릭터를 누르면 그 캐릭터의 스킬이, 화면 위쪽 스테이지 표시를 누르면 보스전이 시작된다.
