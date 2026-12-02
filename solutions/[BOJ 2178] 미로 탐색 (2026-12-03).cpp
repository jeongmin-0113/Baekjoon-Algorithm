// [BOJ 2178] 미로 탐색
// https://www.acmicpc.net/problem/2178
// 시간 제한 1 초 / 메모리 제한 192 MB / 2026-12-03
#include <iostream>
#include <string.h>
#include <algorithm>
using namespace std;

int N,M;

int arr[101][101] = {0,};
int ans[101][101] = {0,};

int dy[4] = {-1, 1, 0, 0};
int dx[4] = {0, 0, -1, 1};

void dfs(int i, int j) {
    for (int k=0;k<4;k++) {
        int nextY = i + dy[k];
        int nextX = j + dx[k];

        if ((nextY >= 1) && (nextY <= N) && (nextX >= 1) && (nextX <= M)) {
            if ((arr[nextY][nextX] == 1) && (ans[nextY][nextX] > (ans[i][j] + 1))) {
                // 길이 있고 더 짧은 거리 있으면 -> ans update
                ans[nextY][nextX] = ans[i][j] + 1;
                dfs(nextY, nextX);
            }
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    fill(&ans[0][0], &ans[0][0] + 101*101, 9999);

    cin >> N >> M;

    // 입력
    string s;
    for (int i=1;i<=N;i++) {
        cin >> s;
        for (int j=0;j<M;j++) {
            arr[i][j+1] = s[j] - '0';
        }
    }

    // 풀이
    ans[1][1] = 1;
    dfs(1,1);

    // 출력
    cout << ans[N][M];

    return 0;
}