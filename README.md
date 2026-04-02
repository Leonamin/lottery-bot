# 소개 

동행복권 사이트내에 계정에 예치금만 넣어두시면 이후 매주 로또와 연금복권을 구입하고 당첨을 체크하여 알려드려요. 복권 종류별 활성화 여부와 구매 수량도 설정할 수 있어요.  

# 사용법 

![](./.github/images/check.png)

- 레포지토리를 `fork`  합니다. 
- Settings - Secrets - Add a new secret 메뉴로 들어갑니다
- 환경 변수들을 만들어 줍니다 (.env.sample 참조) 
- `ENABLE_LOTTO645`, `LOTTO645_COUNT`, `ENABLE_WIN720`, `WIN720_COUNT` 로 구매 대상을 설정할 수 있습니다
- 매주 설정한 복권의 구매 및 당첨 과정을 자동으로 알려드려요 🎉

# Reference 
- https://github.com/roeniss/dhlottery-api
