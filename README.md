# MOBILITYLAB V6X 펌웨어 (ACROXAR V6X)

펌웨어 파일은 이 저장소의 **Releases**에 올리고, 여기에는 수정 내용(패치)과 도구만 둡니다.

| 펌웨어 | 버전 | 사용 기체 | 상태 |
|---|---|---|---|
| PX4 | v1.18.0-ml1 | #8, #9, #10 | 재부팅 시험 통과, **비행 시험 전** |
| ArduPilot Copter | 4.7.3-zfix | #1 ~ #7 | #1, #2, #3 비행함 |

## 주의
- 보드 번호가 65535라서 PODRISE용 파일과 섞여도 QGC가 막아주지 못합니다. 파일 이름을 확인하세요.
- CPU는 400 MHz여야 합니다. 480 MHz로 빌드하면 멈춥니다(STM32H753 rev Y).
- 다른 기체에서 쓰던 SD카드는 첫 PX4 부팅 전에 `parameters_backup.bson`과 `dataman`을 치우세요. 그 기체의 설정이 들어옵니다.
- 탠덤 헬기 믹서는 실물 시험 전입니다.
- 보정값과 기체별 설정은 펌웨어에 들어 있지 않습니다.

## PX4 (`px4/`)
PX4 v1.18.0 + `acroxar-px4-v1.18.0.patch`. 빌드: `px4/build.sh 작업폴더`
- `mobilitylab_acroxar-v6x` 보드 추가 (400 MHz)
- 나침반 RM3100 Z축 반전 보정, 보드 ID 고정
- 탠덤 헬기 믹서 (CA_AIRFRAME 16, 기체 16002)

## ArduPilot (`ardupilot/`)
Acrosa 4.7.3 r05 소스(9a0141ae) + `acroxar-copter-4.7.3-zfix.patch` (나침반 Z축 보정, 버전 이름).
빌드에는 Acrosa 원본 소스가 따로 필요합니다. `build.sh`의 경로는 만든 노트북 기준입니다.

## 라이선스
PX4는 BSD-3-Clause(`px4/LICENSE.PX4`), ArduPilot은 GPLv3(`ardupilot/COPYING.txt`)입니다.
ArduPilot 펌웨어를 외부에 주면 해당 소스 전체도 제공해야 합니다.
