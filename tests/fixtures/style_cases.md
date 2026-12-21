# I/O 가상화 방식 검토

이 문서는 가속기 카드에 적용할 I/O 가상화 방식을 검토한다. 검토 대상은 Emulation, Passthrough, SR-IOV 세 가지다.

## CPU·메모리 가상화는 이렇게 풀었다. I/O 가상화는?

CPU와 메모리는 CPU 벤더가 넣어 둔 HW 지원으로 가상화한다. I/O device는 종류마다 동작이 달라서 같은 방법을 그대로 쓸 수 없다.

## Emulation — Hypervisor가 디바이스를 SW로 흉내낸다

Guest가 레지스터에 접근할 때마다 VM exit이 일어난다. 성능을 높이려 해도 비용 문제에서 만난다.

## Stage-2에 매핑이 있으면 직행, 없으면 trap

Passthrough는 device의 레지스터 영역을 Stage-2 table에 미리 매핑한다. 매핑된 영역에 대한 접근은 Hypervisor를 거치지 않는다.

## 업계는 어떻게 갈렸나

결론부터 — 갈린 기준이 우리 기준과 똑같습니다. 서버용 NIC는 대부분 SR-IOV를 지원하고, 저가형 device는 virtio를 쓴다.

## 정리

방향은 세 갈래, 결정은 하나. 가속기 카드에는 SR-IOV를 적용한다. VM 여러 개가 device 하나를 나눠 쓰면서 Passthrough 수준의 성능을 내는 방식이 SR-IOV뿐이기 때문이다.
